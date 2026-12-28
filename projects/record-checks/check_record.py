"""Clean one mailing record, with a spouse when there is one, and say what a person must still fix.

A rule corrects a value only when the right answer is clear. Everything else is held for a person.
Written for this portfolio. No real or simulated donor data.
Limit: a nickname in the salutation is kept, because the rules cannot tell it from a wrong name."""
import re
import unicodedata

SUFFIXES = {"JR": "Jr.", "SR": "Sr.", "II": "II", "III": "III", "IV": "IV"}
TITLES = {"DR": "Dr.", "PROF": "Prof.", "MD": "MD", "PHD": "PhD", "DDS": "DDS", "ESQ": "Esq."}   # professional, kept anywhere
# Kept only in the title column. In a name column these can be real names, such as JD or Do.
COLUMN_TITLES = {**TITLES, "DMD": "DMD", "DO": "DO", "DVM": "DVM", "EDD": "EdD", "PHARMD": "PharmD", "JD": "JD", "RN": "RN", "CPA": "CPA"}
COURTESY = {"MR", "MRS", "MS", "MISS", "MX", "BROTHER", "SISTER"}                                # removed
DOCTORS = {"Dr.", "MD", "PhD", "DDS", "DMD", "DO", "DVM", "EdD", "PharmD"}
# Null and Test are also real surnames. That is why these are held, not deleted.
PLACEHOLDERS = {"unknown", "n/a", "none", "null", "test", "anonymous"}
JOINT = r"&|\+|\band\b"
BROKEN = r"Ã[^A-Za-z\s]|â€|\ufffd"                       # an accent saved with the wrong encoding
DECEASED = r"\bestate of\b|\bdeceased\b"
COMPANY = r"\b(inc|llc|corp|corporation|company|foundation|trust|ltd)\b"
INSTITUTION = r"\b(correctional|detention|penitentiary|prison|jail|rehab|rehabilitation)\b"
CAMPUS = r"\b(example university|campus box)\b"         # placeholder: put your organization's own addresses here
UNIT_ONLY = r"^\s*(?:(?:apt|apartment|unit|suite|ste)\b\.?|#)\s*[\w-]*\s*$"
FAKE_ZIPS = {"00000", "11111", "99999"}   # 12345 is real: Schenectady, NY
US = {"", "US", "USA", "UNITED STATES", "UNITED STATES OF AMERICA"}   # blank means the source had no country
NOT_MAILED = {**dict.fromkeys(("AA", "AE", "AP"), "military address"), "HI": "Hawaii", "PR": "Puerto Rico",
              **dict.fromkeys(("AS", "GU", "MP", "VI"), "US territory")}
# First digit of the ZIP code expected for each state on the mailing list.
# A few real ZIP codes cross state lines, so a mismatch is held for a person to check, not deleted.
ZIP_START = {s: d for d, states in {
    "0": "CT MA ME NH NJ RI VT", "1": "DE NY PA", "2": "DC MD NC SC VA WV", "3": "AL FL GA MS TN",
    "4": "IN KY MI OH", "5": "IA MN MT ND SD WI", "6": "IL KS MO NE", "7": "AR LA OK TX",
    "8": "AZ CO ID NM NV UT WY", "9": "AK CA OR WA"}.items() for s in states.split()}


def key(word):
    return word.replace(".", "").upper()


def proper(text):
    """MCDONALD-O'BRIEN becomes McDonald-O'Brien."""
    text = re.sub(r"(^|[ \-'’])([^\W\d_])", lambda m: m[1] + m[2].upper(), text.lower())
    return re.sub(r"(^|[ \-])Mc([^\W\d_])", lambda m: m[1] + "Mc" + m[2].upper(), text)


def clean_name(title, first, last):
    """Return (name columns, corrections made, problems to hold)."""
    out = {"title": "", "first": "", "middle": "", "last": "", "suffix": ""}
    fixes, issues = [], []
    for word in re.split(r"[\s,&/]+", title):
        k = key(word)
        if k in COLUMN_TITLES:
            if COLUMN_TITLES[k] not in out["title"].split(", "):
                out["title"] = ", ".join(filter(None, [out["title"], COLUMN_TITLES[k]]))
        elif k and k != "AND":                      # any title that is not professional
            fixes.append(f"Title {word} removed")
    if out["title"]:
        fixes.append(f'Professional title {out["title"]} kept')
    on_file = out["title"]
    first, last = (unicodedata.normalize("NFC", t) for t in (first, last))
    bare = re.sub(r"[\"“(][^\"”)]*[\"”)]", " ", first)
    if bare != first:
        fixes.append("Nickname taken out of the first name")
    for column, text in (("first", bare), ("last", last)):
        keep = []
        for word in text.replace(",", " ").split():
            k = key(word)
            if k in SUFFIXES:
                out["suffix"] = SUFFIXES[k]
            elif k in TITLES:
                if TITLES[k] not in out["title"].split(", "):
                    out["title"] = ", ".join(filter(None, [out["title"], TITLES[k]]))
            elif k in COURTESY and column == "first" and not keep:
                fixes.append(f"Title {word} removed")
            elif column == "first" and keep and len(k) == 1 and k.isalpha():
                out["middle"] = k
            else:
                keep.append(word)
        value = " ".join(keep)
        if len(value) > 2 and (value.isupper() or value.islower()):
            value = proper(value)
            fixes.append("Capital letters corrected")
        out[column] = value
    moved = [label for column, label in (("title", "title"), ("middle", "middle initial"), ("suffix", "suffix"))
             if out[column] and not (column == "title" and out["title"] == on_file)]
    if moved:
        fixes.append("Moved to its own column: " + ", ".join(moved))

    if {first.strip().lower(), last.strip().lower()} & PLACEHOLDERS:
        issues.append("Placeholder used as a name")
    elif re.search(BROKEN, first + last):
        issues.append("Name has broken characters")
    elif re.search(JOINT, first, re.I):
        issues.append("Two people in one first name")
    elif any(not (c.isalpha() or c in " .'’-") for c in out["first"] + out["last"]):
        issues.append("Name has numbers or symbols")
    if not key(out["first"]):
        issues.append("First name is missing")
    if not key(out["last"]):
        issues.append("Last name is missing")
    elif len(key(out["last"])) == 1:
        issues.append("Last name is one character")
    elif out["first"].lower() == out["last"].lower():
        issues.append("First and last name are the same")
    return out, list(dict.fromkeys(fixes)), issues


def first_part(n):
    """First name and middle initial. A single letter gets a period."""
    first = key(n["first"]) + "." if len(key(n["first"])) == 1 else n["first"]
    return first + (f' {n["middle"]}.' if n["middle"] else "")


def full_name(n):
    """Dr. Jordan A. Sample Jr., or Jordan A. Sample, MD. Never both Dr. and MD."""
    titles = [t for t in n["title"].split(", ") if t]
    after = [t for t in titles if t not in ("Dr.", "Prof.")]
    before = [] if after else titles[:1]
    return ", ".join([" ".join(filter(None, [*before, first_part(n), n["last"], n["suffix"]])), *after])


def greeting(n):
    """Dr. Sample for a doctor, J. Sample when only an initial is known, otherwise Jordan."""
    titles = set(n["title"].split(", "))
    if titles & DOCTORS:
        return f'Dr. {n["last"]}'
    if "Prof." in titles:
        return f'Prof. {n["last"]}'
    if len(key(n["first"])) == 1:
        return f'{key(n["first"])}. {n["last"]}'
    return n["first"]


def names_for_letter(person, spouse):
    """Return (addressee, salutation) for one person or a couple."""
    if not spouse:
        return full_name(person), greeting(person)
    a, b = greeting(person), greeting(spouse)
    same_last = person["last"].lower() == spouse["last"].lower()
    if same_last and not any(n[c] for n in (person, spouse) for c in ("title", "suffix")):
        addressee = f'{first_part(person)} and {first_part(spouse)} {person["last"]}'
    else:
        addressee = f"{full_name(person)} and {full_name(spouse)}"
    return addressee, f'Drs. {person["last"]}' if a == b and a.startswith("Dr. ") else f"{a} and {b}"


def check(r):
    """Return name, spouse, addressee, salutation, fixes, issues and status."""
    name, fixes, issues = clean_name(r.get("title", ""), r["first"], r["last"])
    text = f'{r["first"]} {r["last"]}'
    if re.search(COMPANY, text, re.I):
        issues.insert(0, "Company listed as an individual")

    spouse, spouse_text = None, f'{r.get("spouse_first", "")} {r.get("spouse_last", "")}'
    if spouse_text.strip():
        reason = "deceased" if re.search(DECEASED, spouse_text, re.I) else r.get("spouse_flag", "")
        if reason:                                  # opted out, do not contact or deceased
            fixes.append(f"Spouse left off: {reason}")
        else:
            spouse, more_fixes, more_issues = clean_name(r.get("spouse_title", ""), r.get("spouse_first", ""), r.get("spouse_last", ""))
            if (spouse["first"], spouse["last"]) == (name["first"], name["last"]):
                more_issues.append("Same person as the main record")
            fixes += ["Spouse: " + t[0].lower() + t[1:] for t in more_fixes]
            issues += ["Spouse: " + t[0].lower() + t[1:] for t in more_issues]

    addressee, built = names_for_letter(name, spouse)
    given = r["salutation"].strip()
    usable = (len(key(given)) > 1 and key(given.split()[0]) not in COURTESY
              and bool(re.search(JOINT, given, re.I)) == bool(spouse))
    salutation = given if usable else built
    if salutation != given and salutation:
        fixes.append("Salutation rebuilt")

    state, zip5 = r["state"].strip().upper(), r["zip"].strip()[:5]
    country = r.get("country", "").replace(".", "").strip().upper()
    military = re.fullmatch(r"[ADF]PO", r["city"].strip(), re.I)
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

    status = "Hold for correction" if issues else "Ready to mail"
    if re.search(DECEASED, text, re.I):
        issues, status = ["Name shows the person is deceased"], "Exclude"
    elif re.search(INSTITUTION, r["address"], re.I):
        issues, status = ["Institutional address"], "Exclude"
    elif re.search(CAMPUS, r["address"], re.I):
        issues, status = ["The organization's own address"], "Exclude"
    elif country not in US:
        issues, status = ["Address is outside the United States"], "Exclude"
    elif military or state in NOT_MAILED:
        issues, status = ["Outside the mailing area: " + ("military address" if military else NOT_MAILED[state])], "Exclude"
    elif re.fullmatch(r"[A-Z]{2}", state) and state not in ZIP_START:
        issues, status = ["State is not valid"], "Exclude"
    return {"name": name, "spouse": spouse, "addressee": addressee, "salutation": salutation,
            "fixes": fixes, "issues": issues, "status": status}
