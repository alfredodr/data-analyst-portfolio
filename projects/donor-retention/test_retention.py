"""Small hand-checked cases for retention.sql. Usage: python test_retention.py"""
import pathlib
import sqlite3

SQL = (pathlib.Path(__file__).parent / "retention.sql").read_text(encoding="utf-8")


def run(*donors):
    """Each donor is a list of gift dates, or (date, type) pairs.
    Returns {fiscal year: (donors, new, retained, reactivated, lapsed, retention rate)}."""
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE transactions (constituent_id, gift_date, type)")
    for i, gifts in enumerate(donors):
        for g in gifts:
            date, kind = g if isinstance(g, tuple) else (g, "gift")
            con.execute("INSERT INTO transactions VALUES (?, ?, ?)", (i, date, kind))
    return {row[0]: row[1:] for row in con.execute(SQL)}


FY24, FY25, FY26 = "2023-10-01", "2024-10-01", "2025-10-01"

tests = {
    "first gift ever is a new donor": run([FY24]) == {2024: (1, 1, 0, 0, None, None)},
    "gave last year and this year is retained": run([FY24, FY25])[2025] == (1, 0, 1, 0, 0, 100.0),
    "gave before but not last year is reactivated": run([FY24, FY26], [FY25])[2026] == (1, 0, 0, 1, 1, 0.0),
    "rate is retained divided by last year's donors": run([FY24, FY25], [FY24], [FY24], [FY25])[2025] == (2, 1, 1, 0, 2, 33.3),
    "several gifts in one year count as one donor": run([FY24, "2023-12-01", FY25])[2025] == (1, 0, 1, 0, 0, 100.0),
    "May 31 and June 1 are in different fiscal years": run(["2024-05-31", "2024-06-01"]) == {
        2024: (1, 1, 0, 0, None, None), 2025: (1, 0, 1, 0, 0, 100.0)},
    "event registration does not make someone retained": run([(FY24, "event registration"), FY25]) == {
        2025: (1, 1, 0, 0, None, None)},
    "year with no donors before it has no rate": run([FY24], [FY26])[2026] == (1, 1, 0, 0, None, None),
}
for name, ok in tests.items():
    print("pass" if ok else "FAIL", "-", name)
raise SystemExit(0 if all(tests.values()) else 1)
