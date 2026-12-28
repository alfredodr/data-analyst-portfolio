"""Checks the rules in build_lists.sql. Each test case is one situation, not a real person.
Usage: python test_lists.py"""
import pathlib
import sqlite3

SQL = (pathlib.Path(__file__).parent / "build_lists.sql").read_text(encoding="utf-8")
DONORS_FIRST = ["Donors", "Alumni", "Parents", "Faculty and staff", "Potential donors"]
ALUMNI_FIRST = ["Alumni", "Donors", "Parents", "Faculty and staff", "Potential donors"]


def run(roles, order=DONORS_FIRST, channel="mail", opted_out=None, tied=False, **fields):
    """Build a one-person database and return (list_name, first_designation), or None if excluded."""
    row = dict(id=1, is_deceased=0, do_not_contact=0, unsubscribed=0, record_type="individual", looks_like_company=0,
               salutation="ok", addressee="ok", preferred_school=None, last_gift_school=None, school_attended=None)
    row.update(fields)
    con = sqlite3.connect(":memory:")
    con.execute(f"CREATE TABLE constituents ({', '.join(row)})")
    con.execute(f"INSERT INTO constituents VALUES ({', '.join('?' * len(row))})", list(row.values()))
    con.execute("CREATE TABLE constituent_roles (id, role)")
    con.executemany("INSERT INTO constituent_roles VALUES (1, ?)", [(r,) for r in roles])
    con.execute("CREATE TABLE opt_outs (id, campaign)")
    if opted_out:
        con.execute("INSERT INTO opt_outs VALUES (1, ?)", (opted_out,))
    con.execute("CREATE TABLE campaign_priority (role, priority)")
    con.executemany("INSERT INTO campaign_priority VALUES (?, ?)", [(r, 0 if tied else i) for i, r in enumerate(order)])
    found = con.execute(SQL, {"channel": channel, "campaign": "Giving Day"}).fetchall()
    assert len(found) <= 1, "one person landed on two lists"
    return found[0][1:] if found else None


tests = {
    "three roles, one list": run(["Alumni", "Parents", "Donors"])[0] == "Donors",
    "changed priority moves the person": run(["Alumni", "Parents", "Donors"], ALUMNI_FIRST)[0] == "Alumni",
    "deceased is removed": run(["Donors"], is_deceased=1) is None,
    "do not contact is removed": run(["Alumni"], do_not_contact=1) is None,
    "opted out of this campaign is removed": run(["Alumni"], opted_out="Giving Day") is None,
    "opted out of another campaign is kept": run(["Alumni"], opted_out="Homecoming") is not None,
    "unsubscribed is removed from email": run(["Alumni"], unsubscribed=1, channel="email") is None,
    "unsubscribed from email can still get mail": run(["Alumni"], unsubscribed=1) is not None,
    "company listed as a person is held": run(["Donors"], looks_like_company=1) is None,
    "company recorded correctly is kept": run(["Donors"], record_type="organization", looks_like_company=1) is not None,
    "missing salutation is held": run(["Parents"], salutation=None) is None,
    "blank salutation is held": run(["Parents"], salutation="  ") is None,
    "one-character salutation is held": run(["Parents"], salutation="J") is None,
    "one-character addressee is held": run(["Parents"], addressee="J") is None,
    "equal priority gives the same list every time":
        run(["Donors", "Alumni"], tied=True)[0] == run(["Alumni", "Donors"], tied=True)[0] == "Alumni",
    "stated preference wins the designation": run(["Alumni"], preferred_school="Music", school_attended="Law")[1] == "Music",
    "on the alumni list, their school comes before a past gift":
        run(["Alumni"], last_gift_school="Law", school_attended="Music")[1] == "Music",
    "on the donor list, a past gift comes before their school":
        run(["Alumni", "Donors"], last_gift_school="Law", school_attended="Music")[1] == "Law",
    "graduate defaults to their own school": run(["Alumni"], school_attended="Law")[1] == "Law",
}
for name, ok in tests.items():
    print("pass" if ok else "FAIL", "-", name)
raise SystemExit(0 if all(tests.values()) else 1)
