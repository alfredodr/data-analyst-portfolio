"""Runs the sample list through clean_list. Usage: python test_clean_list.py"""
import pathlib

import pandas as pd

from clean_list import clean_list

df = pd.read_csv(pathlib.Path(__file__).parent / "sample_list.csv", dtype=str, keep_default_na=False)
out = clean_list(df).set_index("id")
ids = lambda status: list(out.index[out["status"] == status])
tests = {
    "every record comes out once": len(out) == len(df) and out.index.is_unique,
    "ready": ids("Ready to mail") == ["1", "2", "3", "5"],
    "held, with a repeated address on both records": ids("Hold for correction") == ["4", "6", "7", "8", "9"],
    "excluded": ids("Exclude") == ["10", "11", "12", "13"],
    "professional title kept, the other removed": out.loc["1", "addressee"] == "Dr. Jordan A. Sample Jr. and Alex Rivera",
    "couple on one line": out.loc["2", "addressee"] == "Casey and Robin Sample",
    "both lines keep the last name": list(out.loc["2", ["addressee_line_1", "addressee_line_2"]]) == ["Casey Sample", "Robin Sample"],
    "spouse who opted out is on neither line": "Morgan" not in " ".join(out.loc["3", ["addressee", "addressee_line_2", "salutation"]]),
    "ZIP code keeps its first zero": out.loc["3", "zip"] == "02118",
    "surname Null is read as a name and held, not lost": out.loc["4", "last"] == "Null",
}
for name, ok in tests.items():
    print("pass" if ok else "FAIL", "-", name)
raise SystemExit(sum(not ok for ok in tests.values()))
