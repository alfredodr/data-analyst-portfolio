"""Usage: python test_record.py"""
import json
import pathlib
from check_record import check

bad = 0
for c in json.loads((pathlib.Path(__file__).parent / "cases.json").read_text(encoding="utf-8")):
    name, issues, status = check(c["r"])
    ok = list(name.values()) == c["name"] and status == c["status"] and len(issues) == c["issues"]
    bad += not ok
    print("pass" if ok else f"FAIL {name} {issues} {status}", "-", c["n"])
raise SystemExit(bad)
