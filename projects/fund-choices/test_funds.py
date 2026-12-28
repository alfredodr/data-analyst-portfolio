"""Usage: python test_funds.py"""
from choose_funds import GENERAL, choose_funds

MUSIC, LAW = "School of Music Scholarship Fund", "School of Law Scholarship Fund"
many = ["Library Fund", "Athletics Fund", "Student Emergency Fund", LAW, MUSIC]

tests = {
    "alumni see their school first": choose_funds("Alumni", "Music", ["Library Fund"]) == ([MUSIC, "Library Fund", *GENERAL], []),
    "donors see the fund they gave to first": choose_funds("Donors", "Music", ["Library Fund"]) == (["Library Fund", MUSIC, *GENERAL], []),
    "no school and no gifts gives the general funds": choose_funds("Parents") == (GENERAL, []),
    "two spellings of one fund are one choice":
        choose_funds("Donors", None, ["The Library Fund", "library fund.", "Gen. Schol. Fund"]) == (["Library Fund", *GENERAL], []),
    "a school fund is not repeated as a past gift": choose_funds("Alumni", "Law", [LAW]) == ([LAW, *GENERAL], []),
    "never more than five": choose_funds("Donors", None, many) == (many, []),
    "an unknown name is held for review": choose_funds("Donors", None, ["Libary Fnd"]) == (GENERAL, ["Libary Fnd"]),
    "blank past gifts are ignored": choose_funds("Donors", None, ["", None, " "]) == (GENERAL, []),
    "a school with no fund still gets the general funds": choose_funds("Alumni", "Dance") == (GENERAL, []),
}
for name, ok in tests.items():
    print("pass" if ok else "FAIL", "-", name)
raise SystemExit(0 if all(tests.values()) else 1)
