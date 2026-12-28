"""Small hand-checked cases for touchpoints.sql. Usage: python test_touchpoints.py"""
import pathlib
import sqlite3

SQL = (pathlib.Path(__file__).parent / "touchpoints.sql").read_text(encoding="utf-8")
NONE = "no contact before gift"


def run(*people):
    """Each person is (contacts, transactions). Returns rows of (last channel, donors, average touches)."""
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE solicitations (constituent_id, sent_date, channel)")
    con.execute("CREATE TABLE transactions (constituent_id, gift_date, type)")
    for i, (contacts, transactions) in enumerate(people):
        con.executemany("INSERT INTO solicitations VALUES (?, ?, ?)", [(i, *c) for c in contacts])
        con.executemany("INSERT INTO transactions VALUES (?, ?, ?)", [(i, *t) for t in transactions])
    return con.execute(SQL).fetchall()


three = ([("2025-01-01", "email"), ("2025-02-01", "email"), ("2025-03-01", "mail"), ("2025-09-01", "email")],
         [("2025-03-10", "gift"), ("2025-10-01", "gift")])
one = ([("2025-01-01", "mail")], [("2025-01-05", "gift")])

tests = {
    "only contacts before the first gift count": run(three) == [("mail", 1, 3.0)],
    "average across donors": run(three, one) == [("mail", 2, 2.0)],
    "event registration is not a gift": run(([("2025-01-01", "email")], [("2025-01-05", "event registration")])) == [],
    "registration before the gift does not end the count": run((
        [("2025-01-01", "mail"), ("2025-02-01", "email")],
        [("2025-01-20", "event registration"), ("2025-02-02", "gift")])) == [("email", 1, 2.0)],
    "gift with no contact is kept": run(([], [("2025-01-05", "gift")])) == [(NONE, 1, 0.0)],
    "contact only after the gift is no contact before it": run((
        [("2025-02-01", "email")], [("2025-01-05", "gift")])) == [(NONE, 1, 0.0)],
    "contact on the gift date counts": run(([("2025-01-05", "email")], [("2025-01-05", "gift")])) == [("email", 1, 1.0)],
    "same date: mail counts as last": run((
        [("2025-01-01", "mail"), ("2025-01-01", "email")], [("2025-01-05", "gift")])) == [("mail", 1, 2.0)],
    "same date: the order of the rows does not matter": run((
        [("2025-01-01", "email"), ("2025-01-01", "mail")], [("2025-01-05", "gift")])) == [("mail", 1, 2.0)],
}
for name, ok in tests.items():
    print("pass" if ok else "FAIL", "-", name)
raise SystemExit(0 if all(tests.values()) else 1)
