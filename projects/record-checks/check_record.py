"""Standardize one constituent record before a mailing, and say what is wrong with it.
Rules only. No real or simulated donor data."""
import re

SUFFIXES = {"JR": "Jr.", "SR": "Sr.", "II": "II", "III": "III", "IV": "IV"}
TITLES = {"DR": "Dr.", "MD": "MD", "PHD": "PhD"}
COMPANY = r"\b(inc|llc|corp|corporation|company|foundation|trust|ltd)\b"
INSTITUTION = r"\b(correctional|detention|penitentiary|prison|jail|rehab|rehabilitation)\b"
UNIT_ONLY = r"^\s*(?:(?:apt|apartment|unit|suite|ste)\b\.?|#)\s*[\w-]*\s*$"
FAKE_ZIPS = {"00000", "11111", "99999"}   # 12345 is real: Schenectady, NY
# First digit of the ZIP code expected for each state, territory and military region.
# A few real ZIP codes cross state lines, so a mismatch is held for a person to check, not deleted.
ZIP_START = {s: d for d, states in {
    "0": "CT MA ME NH NJ RI VT PR VI AE", "1": "DE NY PA", "2": "DC MD NC SC VA WV", "3": "AL FL GA MS TN AA",
    "4": "IN KY MI OH", "5": "IA MN MT ND SD WI", "6": "IL KS MO NE", "7": "AR LA OK TX",
    "8": "AZ CO ID NM NV UT WY", "9": "AK CA HI OR WA GU AS MP AP"}.items() for s in states.split()}


def split_name(first, last):
    """Move suffixes, titles and middle initials out of the name columns."""
    out = {"title": "", "first": "", "middle": "", "last": "", "suffix": ""}
    for column, text in (("first", first), ("last", last)):
        keep = []
        for word in text.replace(",", " ").split():
            key = word.replace(".", "").upper()
            if key in SUFFIXES:
                out["suffix"] = SUFFIXES[key]
            elif key in TITLES:
                if TITLES[key] not in out["title"]:      # "Dr." and "MD" can both be present
                    out["title"] = ", ".join(filter(None, [out["title"], TITLES[key]]))
            elif column == "first" and keep and len(key) == 1:
                out["middle"] = key
            else:
                keep.append(word)
        out[column] = " ".join(keep)
    return out


def check(r):
    """Return (clean name columns, list of issues, status)."""
    name = split_name(r["first"], r["last"])
    issues, state, zip5 = [], r["state"].strip().upper(), r["zip"].strip()[:5]
    if re.search(COMPANY, f'{r["first"]} {r["last"]}', re.I):
        issues.append("Company listed as an individual")
    if not r["address"].strip():
        issues.append("Address line 1 is missing")
    elif re.match(UNIT_ONLY, r["address"], re.I):
        issues.append("Address line 1 has only a unit number")
    if not re.fullmatch(r"[^\W\d_](?:[^\W\d_]|[ .'\-])+", r["city"].strip()):
        issues.append("City name is missing or not valid")
    if not state:
        issues.append("State is missing")
    elif state not in ZIP_START:
        issues.append("State is not valid")
    if not zip5:
        issues.append("ZIP code is missing")
    elif not re.fullmatch(r"\d{5}", zip5) or zip5 in FAKE_ZIPS:
        issues.append("ZIP code is not real")
    elif state in ZIP_START and zip5[0] != ZIP_START[state]:
        issues.append("ZIP code does not match the state")
    if len(r["salutation"].strip()) <= 1:
        issues.append("Salutation is missing or one character")
    if re.search(INSTITUTION, r["address"], re.I):
        return name, ["Institutional address"], "Exclude"
    return name, issues, "Hold for correction" if issues else "Ready to mail"
