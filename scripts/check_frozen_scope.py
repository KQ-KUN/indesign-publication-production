#!/usr/bin/env python3
"""Fail when current Git changes intersect scopes marked frozen in MODULE_STATUS."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def git_paths(repo, *args):
    raw = subprocess.check_output(["git", *args, "-z"], cwd=repo)
    return set(raw.decode("utf8").split("\0")) - {""}


def snapshot(repo, names):
    result = {}
    for name in names:
        path = repo/name
        if not path.resolve().is_relative_to(repo) or not path.exists():
            raise ValueError("Missing or external scope: "+name)
        for f in [path, *path.rglob("*")]:
            if f.is_symlink() or not f.resolve().is_relative_to(repo):
                raise ValueError("External link in frozen scope")
            if f.is_file():
                digest = hashlib.sha256()
                with f.open("rb") as source:
                    for chunk in iter(lambda:source.read(1024*1024),b""):
                        digest.update(chunk)
                result[f.relative_to(repo).as_posix()] = digest.hexdigest()
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, nargs="?", default=Path.cwd())
    parser.add_argument("--status", default="workflow/MODULE_STATUS.json")
    parser.add_argument("--base", help="Trusted approval commit")
    parser.add_argument("--snapshot",type=Path)
    parser.add_argument("--check",type=Path)
    parser.add_argument("--scope",action="append",default=[])
    args = parser.parse_args()

    repo = args.repo.resolve()
    status_path = repo / args.status
    if not status_path.resolve().is_relative_to(repo):
        parser.error("Status must be inside project")
    args.status = status_path.resolve().relative_to(repo).as_posix()
    if args.check:
        expected = json.loads(args.check.read_text("utf8"))
        try:
            current = snapshot(repo, expected["scope"])
            bad = sorted(k for k in current.keys() | expected["files"].keys() if current.get(k)!=expected["files"].get(k))
        except ValueError as exc:
            bad = [str(exc)]
        print(json.dumps({"valid":not bad,"violations":bad}))
        return int(bool(bad))
    if args.snapshot:
        scope = list(args.scope)
        if status_path.exists():
            scope.append(args.status)
            for module in json.loads(status_path.read_text("utf-8-sig")).values():
                if module.get("frozen") or module.get("status")=="FROZEN":
                    scope.extend(module["scope"])
        if not scope:
            parser.error("Provide --scope or a status file")
        data = snapshot(repo,scope)
        with args.snapshot.open("x",encoding="utf8") as out:
            json.dump({"scope":scope,"files":data},out,sort_keys=True)
        return 0
    base = args.base or "HEAD"
    if base.startswith("-"):
        parser.error("Expected a commit")
    try:
        raw = subprocess.check_output(["git","show",base+":"+args.status],cwd=repo,stderr=subprocess.PIPE)
    except subprocess.CalledProcessError:
        print(json.dumps({"valid":False,"error":"Approval status missing at baseline. Set --base or use --snapshot for folder projects."}))
        return 1
    status = json.loads(raw.decode("utf-8-sig"))
    frozen: dict[str, str] = {}
    for module_name, module in status.items():
        if module.get("frozen") is True or module.get("status")=="FROZEN":
            for item in module.get("scope", []):
                frozen[item.replace("\\", "/").rstrip("/")] = module_name

    frozen[args.status] = "approval record"
    changed = git_paths(repo,"diff","--no-renames","--name-only",base,"HEAD")
    changed |= git_paths(repo, "diff", "--no-renames", "--name-only")
    changed |= git_paths(repo, "diff", "--no-renames", "--cached", "--name-only")
    changed |= git_paths(repo, "ls-files", "--others", "--exclude-standard")

    violations: list[dict[str, str]] = []
    for path in sorted(changed):
        for scope, module_name in frozen.items():
            if path == scope or path.startswith(scope + "/"):
                violations.append({"path": path, "module": module_name, "scope": scope})

    print(json.dumps({
        "repo": str(repo),
        "changed_count": len(changed),
        "frozen_scope_count": len(frozen),
        "valid": not violations,
        "violations": violations,
    }, ensure_ascii=False, indent=2))
    return 0 if not violations else 1


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
