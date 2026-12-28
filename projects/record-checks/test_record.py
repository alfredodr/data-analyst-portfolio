"""Each case changes a few fields of one clean record. Usage: python test_record.py"""
import json
import pathlib

from check_record import check

data = json.loads((pathlib.Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))
bad = 0
for case in data["cases"]:
    got = check({**data["base"], **case["r"]})
    for person in ("name", "spouse"):
        got[person] = list(got[person].values()) if got[person] else None
    wrong = {k: got[k] for k in case if k in got and got[k] != case[k]}
    bad += bool(wrong)
    print(f"FAIL {wrong}" if wrong else "pass", "-", case["n"])
raise SystemExit(bad)
