"""Emit blind prompts or compare recorded decisions against the answer key."""
import json
import sys
from pathlib import Path

cases = json.loads(Path(__file__).with_name("cases.json").read_text("utf8"))
if len(sys.argv) == 1:
    print(json.dumps({c["id"]: c["prompt"] for c in cases},indent=2))
else:
    responses = json.loads(Path(sys.argv[1]).read_text("utf8"))
    failed = [c["id"] for c in cases if sorted(responses.get(c["id"], [])) != sorted(c["expected"])]
    print(json.dumps({"total":len(cases),"failed":failed,"passed":len(cases)-len(failed)}))
    sys.exit(bool(failed))
