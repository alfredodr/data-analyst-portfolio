"""Pick up to five funds to print on one person's letter, with standard names and no repeats.
Rules written for this portfolio. The fund and school names are placeholders."""
import re

MAX_FUNDS = 5
GENERAL = ["General Scholarship Fund", "Greatest Needs Fund"]          # offered to everyone, last
SCHOOL_FUND = {"Music": "School of Music Scholarship Fund", "Law": "School of Law Scholarship Fund"}
STANDARD = [*GENERAL, *SCHOOL_FUND.values(), "Library Fund", "Athletics Fund", "Student Emergency Fund"]


def key(name):
    """Reduce a fund name to a form where small spelling differences disappear."""
    words = re.sub(r"[^a-z0-9 ]", " ", name.lower().replace("&", " and ")).split()
    short = {"schol": "scholarship", "sch": "school", "gen": "general"}
    return " ".join(short.get(w, w) for w in words if w != "the")


BY_KEY = {key(name): name for name in STANDARD}


def choose_funds(list_name, school=None, past_funds=()):
    """Return (funds for columns 1 to 5, names a person must review).

    Alumni see their own school first. Everyone else sees the funds they gave to first.
    A name that matches no standard fund is reported, not guessed.
    """
    own_school = [SCHOOL_FUND[school]] if school in SCHOOL_FUND else []
    past = [name for name in past_funds if name and name.strip()]
    order = own_school + past if list_name == "Alumni" else past + own_school
    funds, review = [], []
    for name in order + GENERAL:
        standard = BY_KEY.get(key(name))
        if standard is None:
            review.append(name)
        elif standard not in funds:
            funds.append(standard)
    return funds[:MAX_FUNDS], review
