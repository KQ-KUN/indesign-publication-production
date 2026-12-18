"""Package public Skill resources; omit repository internals and generated artifacts."""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def public_files(root: Path) -> list[Path]:
    names = json.loads((root / "distribution-files.json").read_text(encoding="utf-8"))["files"]
    if not isinstance(names, list) or not names or any(not isinstance(name, str) for name in names):
        raise ValueError("Distribution manifest must contain explicit public relative paths.")
    if len({n.casefold() for n in names}) != len(names):
        raise ValueError("Duplicate public path")
    files = []
    for name in names:
        relative = Path(name)
        if not name or ":" in name or name != relative.as_posix() or relative.is_absolute() or "\\" in name or any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
            raise ValueError("Invalid distribution path: " + name)
        if relative.suffix.lower() not in {".md",".py",".ps1",".jsx",".txt",".yaml",".json"} and name!="LICENSE":
            raise ValueError("Unexpected public file type")
        path = root / relative
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("Distribution file escapes Skill directory: " + name)
        files.append(path)
    return sorted(set(files))


def package(root: Path, output: Path, profile="local") -> dict:
    if profile not in {"local","agensi"} or output.suffix.lower()!=".zip":
        raise ValueError("Select a release profile and .zip output")
    files = public_files(root)
    if any(not p.is_file() or p.is_symlink() for p in files):
        raise ValueError("Missing public file or symlink; inspect package input.")
    if output.resolve() in [p.resolve() for p in files]:
        raise ValueError("Package output must not overwrite a public source file.")
    data = {p.relative_to(root).as_posix():p.read_bytes().replace(b"\r\n",b"\n") for p in files}
    data["README.md"] = data["README.md"].replace(b"![Low Tide, three fictional pages](preview.png)",b"Run scripts/tide.jsx to create the preview.").replace(b"[Open the three-page sample](Low-Tide.pdf)",b"")
    if profile == "agensi":
        keep = json.loads((root/"distribution-files.json").read_text())["agensi"]
        data = {name:data[name] for name in keep}
        geometry = data["references/image-geometry.md"].decode()
        geometry = geometry.replace("python scripts/image_layout.py validate plan.json native.json --tolerance 0.5","")
        geometry = geometry[:geometry.index("Include "+chr(96)+"scripts/image_layout_host.jsx")].rstrip()
        if geometry.splitlines()[-1].startswith("#"):
            geometry = geometry.rsplit("#",2)[0].rstrip()
        data["references/image-geometry.md"] = (geometry+"\n").encode()
        code = data["scripts/image_layout.py"].decode()
        code = code[:code.index("def overlap(")] + code[code.index("def main("):]
        code = code[:code.index('    p = sub.add_parser("validate")')] + code[code.index("    args = parser"):]
        code = code[:code.index("        else:\n            result = validate_geometry")] + code[code.index("    except (LayoutException, OSError, KeyError, TypeError) as error:"):]
        data["scripts/image_layout.py"] = code.replace("validate native objects","review crops").encode()
        core = data["SKILL.md"].decode()
        data["SKILL.md"] = (core[:core.index("Resolve resources")] + """Agensi edition. Use supplied text resources on demand. Run each shipped script unchanged in isolation following the platform temporary-file rules. Available tools are image_layout.py plan/inspect (Pillow for raster files), check_copy.py for DOCX style and body checks, and inspect_pdf_artwork.py (pypdf). Use only authorized user files. Local build, validate, Git and host instructions in references are handoff context. Prepare specifications and original JSX for a designer to run through the Scripts panel. Report host and visual checks separately.
Example: plan with a JSON input {"column_width":73,"available_height":150,"images":[{"id":"a","width_px":1200,"height_px":600}]}.
For a fictional sample use Low Tide, 185 × 260 mm, teal cover, two 73 mm columns, a panoramic print and paired captioned studies.

""" + core[core.index("In ordinary folders"):core.index("Use the existing checked-in runner")] + core[core.index("## External PDF"):core.index("## Freeze")]).encode()
        data["SKILL.md"] = re.sub(b"(?m)^description: .*",b"description: Plan Adobe InDesign publications, calculate five image layouts, check DOCX styles and text, inspect raster bounds and PDF geometry, and prepare designer handoffs.",data["SKILL.md"])
        if len(data)>201 or sum(len(v.decode()) for v in data.values())>6000000 or any(len(v)>20000 for k,v in data.items() if k.startswith("scripts/")):
            raise ValueError("MCP budget exceeded")
    if profile == "local":
        for key,raw in data.items():
            if key.endswith(".jsx"):
                if not raw.startswith(b"\xef\xbb\xbf"):
                    raise ValueError("Missing JSX BOM")
                for dep in re.findall(r'(?m)^#include\s+"([^"]+)"',raw.decode("utf-8-sig")):
                    if dep=="../.artifacts/image-layout/request.jsx" and "scripts/image_layout_examples.py" in data:
                        continue
                    if (Path(key).parent/dep).as_posix() not in data:
                        raise ValueError("Missing JSX include")
    skill = data["SKILL.md"].decode()
    header = skill.split("---",2)
    if len(header)==3 and any(len(re.findall("^"+key+":",header[1],re.M))!=1 for key in ("name","license","description")):
        raise ValueError("Duplicate or missing metadata")
    if len(header)!=3 or header[0] or not all(re.search(pattern,header[1],re.M) for pattern in ("^name: indesign-publication-production$","^description: .{1,1024}$","^license: MIT$")) or b"MIT License" not in data["LICENSE"]:
        raise ValueError("Invalid metadata/license")
    for name,raw in data.items():
        if name.endswith(".md"):
            for link in re.findall(r"\]\(([^)]+)\)",raw.decode()):
                if not link.startswith(("https://","http://","#")) and (Path(name).parent/link.split("#")[0]).as_posix() not in data:
                    raise ValueError("Missing link "+link)
    if len(data)>1000 or sum(map(len,data.values()))>=50000000:
        raise ValueError("Package exceeds limits")
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name,raw in sorted(data.items()):
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED)
    with tempfile.TemporaryDirectory() as temp, zipfile.ZipFile(output) as z:
        z.extractall(temp)
        if output.stat().st_size>=50000000 or any((Path(temp)/n).read_bytes()!=v for n,v in data.items()):
            raise ValueError("Archive verification failed")
    return {"file": str(output), "files": len(data),"manifest":sorted(data),"bytes":output.stat().st_size, "sha256": hashlib.sha256(output.read_bytes()).hexdigest()}


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--profile",choices=["local","agensi"],default="local")
    args = parser.parse_args()
    print(json.dumps(package(ROOT, args.out,args.profile), ensure_ascii=False, indent=2))
