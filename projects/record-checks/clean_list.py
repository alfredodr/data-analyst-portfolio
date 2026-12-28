"""Clean a whole mailing list with pandas and split it into ready, hold and exclude files.

It follows the steps of the pandas notebooks I used at work, rewritten for this portfolio:
clean both names, build the addressee and salutation, and split the addressee into two lines.
Column names and records here are made up.
Usage: python clean_list.py sample_list.csv output_folder"""
import pathlib
import sys

import pandas as pd

from check_record import check, full_name

FIELDS = ["title", "first", "last", "spouse_title", "spouse_first", "spouse_last", "spouse_flag",
          "address", "city", "state", "zip", "country", "salutation"]


def clean_row(row):
    got = check(row)
    return pd.Series({
        "status": got["status"],
        "addressee": got["addressee"],
        "addressee_line_1": full_name(got["name"]),       # built from the names, not by splitting on "and",
        "addressee_line_2": full_name(got["spouse"]) if got["spouse"] else "",   # so "Jordan and Alex Sample" keeps both last names
        "salutation": got["salutation"],
        "problems": "; ".join(got["issues"]),
        "changes": "; ".join(got["fixes"]),
    })


def clean_list(df):
    missing = [c for c in ["id", *FIELDS] if c not in df.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    out = df.drop(columns="salutation").join(df[FIELDS].apply(clean_row, axis=1))

    # The same address on two mailable records may be one household. A person decides.
    place = (df["address"] + " " + df["zip"].str[:5]).str.lower().str.replace(r"[^a-z0-9]+", " ", regex=True).str.strip()
    ready = out["status"].eq("Ready to mail")
    repeated = place.where(ready).duplicated(keep=False) & ready
    out.loc[repeated, "status"] = "Hold for correction"
    out.loc[repeated, "problems"] = "Same address as another record"
    return out


def main(source, folder):
    # Read everything as text: ZIP codes keep their first zero, and the surname Null is not read as blank.
    df = pd.read_csv(source, dtype=str, keep_default_na=False)
    out = clean_list(df)
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for status, name in (("Ready to mail", "ready"), ("Hold for correction", "hold"), ("Exclude", "exclude")):
        part = out[out["status"] == status]
        part.to_csv(folder / f"{name}.csv", index=False, encoding="utf-8-sig")   # Excel reads the accents correctly
        print(f"{status}: {len(part)}")
    print(f"Total: {len(out)} of {len(df)} records")


if __name__ == "__main__":
    main(*sys.argv[1:3])
