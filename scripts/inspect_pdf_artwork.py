#!/usr/bin/env python3
"""Read-only validation for print PDF page and trim/bleed geometry."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from pypdf import PdfReader


MM_PER_PT = 25.4 / 72


def box_mm(box: Any) -> list[float]:
    return [float(value) * MM_PER_PT for value in box]


def close(actual: float, expected: float, tolerance: float) -> bool:
    return abs(actual - expected) <= tolerance


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--pages", type=int, default=1)
    parser.add_argument("--trim-mm", type=float, nargs=2, metavar=("WIDTH", "HEIGHT"), required=True)
    parser.add_argument("--bleed-mm", type=float, default=0)
    parser.add_argument("--rotation", type=int, default=0)
    parser.add_argument("--sha256")
    parser.add_argument("--tolerance-mm", type=float, default=0.001)
    parser.add_argument("--edges-mm", nargs=4,type=float,metavar=("LEFT","BOTTOM","RIGHT","TOP"))
    args = parser.parse_args()

    payload = args.pdf.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    reader = PdfReader(args.pdf)
    errors: list[str] = []

    if reader.is_encrypted:
        errors.append("PDF is encrypted")
        result = {
            "path": str(args.pdf.resolve()),
            "sha256": digest,
            "encrypted": True,
            "page_count": None,
            "pages": [],
            "valid": False,
            "errors": errors,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1

    if len(reader.pages) != args.pages:
        errors.append(f"page count {len(reader.pages)} != {args.pages}")
    if args.sha256 and digest.lower() != args.sha256.lower():
        errors.append("SHA-256 mismatch")

    import math
    edges = args.edges_mm or [args.bleed_mm]*4
    if not all(math.isfinite(x) and x>=0 for x in [*edges,*args.trim_mm,args.tolerance_mm]) or min(args.trim_mm)<=0:
        parser.error("Invalid dimensions")
    left,bottom,right,top = edges
    expected_media = (args.trim_mm[0]+left+right,args.trim_mm[1]+bottom+top)
    pages: list[dict[str, Any]] = []
    for index, page in enumerate(reader.pages):
        unit = float(page.get("/UserUnit",1))
        if not 0 < unit <= 75000 or page.rotation % 90:
            errors.append(f"page {index+1} invalid unit or rotation")
            unit = 1
        explicit = [key for key in ("/MediaBox","/CropBox","/BleedBox","/TrimBox","/ArtBox") if key in page]
        boxes = {
            "media": box_mm(page.mediabox),
            "crop": box_mm(page.cropbox),
            "trim": box_mm(page.trimbox),
            "bleed": box_mm(page.bleedbox),
            "art": box_mm(page.artbox),
        }
        boxes = {k:[v*unit for v in box] for k,box in boxes.items()}
        def size(k):
            x,y,r,t = boxes[k]
            return r-x,t-y
        media_size,crop_size,bleed_size,trim_size = map(size,("media","crop","bleed","trim"))
        tol = args.tolerance_mm
        for outer,inner in (("media","crop"),("crop","bleed"),("bleed","trim"),("crop","art")):
            a,b = boxes[outer],boxes[inner]
            if min(size(inner))<=0 or any(a[i]>b[i]+tol or a[i+2]<b[i+2]-tol for i in (0,1)):
                errors.append(f"page {index+1} {inner} outside {outer}")
        if not all(close(a, e, args.tolerance_mm) for a, e in zip(media_size, expected_media)):
            errors.append(f"page {index + 1} MediaBox size {media_size} != {expected_media}")
        if not all(close(a, e, args.tolerance_mm) for a, e in zip(trim_size, args.trim_mm)):
            errors.append(f"page {index + 1} TrimBox size {trim_size} != {tuple(args.trim_mm)}")
        if not all(close(a, e, args.tolerance_mm) for a, e in zip(crop_size, expected_media)):
            errors.append(f"page {index + 1} CropBox size {crop_size} != {expected_media}")
        if not all(close(a, e, args.tolerance_mm) for a, e in zip(bleed_size, expected_media)):
            errors.append(f"page {index + 1} BleedBox size {bleed_size} != {expected_media}")
        if page.rotation != args.rotation:
            errors.append(f"page {index + 1} rotation {page.rotation} != {args.rotation}")
        x,y = boxes["media"][:2]
        expected_trim = [x+left,y+bottom,x+left+args.trim_mm[0],y+bottom+args.trim_mm[1]]
        if any(abs(a-b)>tol for a,b in zip(boxes["trim"],expected_trim)):
            errors.append(f"page {index+1} TrimBox offsets differ")
        pages.append({"index": index + 1, "rotation": page.rotation, "boxes_mm": boxes,"unit":unit,"present_before_defaults":explicit,"display_trim_mm":trim_size[::-1] if page.rotation%180 else trim_size})

    result = {
        "path": str(args.pdf.resolve()),
        "sha256": digest,
        "encrypted": reader.is_encrypted,
        "page_count": len(reader.pages),
        "pages": pages,
        "valid": not errors,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
