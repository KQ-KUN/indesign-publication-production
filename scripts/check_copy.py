"""Check explicit DOCX body paragraph styles and compare ordered host paragraphs."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def inspect(source, mapping, observed=None):
    if not isinstance(mapping,dict) or not mapping or any(not isinstance(v,str) or not v.strip() for v in mapping.values()):
        raise ValueError("Expected a nonempty destination name for every style ID")
    with zipfile.ZipFile(source) as z:
        info = z.getinfo("word/document.xml")
        if info.file_size > 64*1024*1024:
            raise ValueError("Split large manuscript before inspection")
        xml = z.read(info)
    if b"<!DOCTYPE" in xml.upper():
        raise ValueError("Unexpected document type")
    body = ET.fromstring(xml).find(W+"body")
    if body is None:
        raise ValueError("Expected transitional WordprocessingML body")
    rows, issues = [], []
    for tag in ("ins","del","moveFrom","moveTo","fldChar","fldSimple","txbxContent","altChunk","footnoteReference","endnoteReference","sym","oMath"):
        if any(x.tag.endswith("}"+tag) for x in body.iter()):
            issues.append("review:"+tag)
    for i,p in enumerate(body.iter(W+"p"),1):
        style = p.find(W+"pPr/"+W+"pStyle")
        key = style.get(W+"val") if style is not None else None
        if key not in mapping:
            issues.append(f"unmapped:{i}:{key}")
        text = "".join((x.text or "") if x.tag==W+"t" else "\t" if x.tag==W+"tab" else "\n"
                       for x in p.iter() if x.tag in {W+"t",W+"tab",W+"br",W+"cr"})
        rows.append({"style":mapping.get(key),"text":text})
    if not rows:
        issues.append("empty body")
    if observed is not None:
        if not isinstance(observed,list):
            raise ValueError("Expected an ordered array of paragraphs")
        if len(rows)!=len(observed):
            issues.append("paragraph count")
        issues.extend(f"mismatch:{i}" for i,(a,b) in enumerate(zip(rows,observed),1) if a!=b)
    return {"valid":not issues,"paragraphs":len(rows),"issues":issues,
            "compared":observed is not None,"body_sha256":hashlib.sha256(json.dumps(rows).encode()).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx",type=Path)
    parser.add_argument("mapping",type=Path)
    parser.add_argument("--observed",type=Path)
    args = parser.parse_args()
    try:
        observed = json.loads(args.observed.read_text("utf-8-sig")) if args.observed else None
        if args.observed and not isinstance(observed,list):
            raise ValueError("Expected an ordered array of paragraphs")
        result = inspect(args.docx,json.loads(args.mapping.read_text("utf-8-sig")),observed)
    except (OSError,ValueError,KeyError,ET.ParseError,zipfile.BadZipFile) as error:
        result = {"valid":False,"error":str(error)}
    print(json.dumps(result))
    raise SystemExit(int(not result["valid"]))
