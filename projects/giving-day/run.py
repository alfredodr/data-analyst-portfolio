"""Load the published figures into SQLite and run analysis.sql. Usage: python run.py"""
import pathlib
import sqlite3
import pandas as pd

here = pathlib.Path(__file__).parent
con = sqlite3.connect(":memory:")
pd.read_csv(here / "published_figures.csv").to_sql("published_figures", con, index=False)
for query in (here / "analysis.sql").read_text(encoding="utf-8").split(";"):
    if "SELECT" in query:
        print(pd.read_sql(query, con).to_string(index=False), "\n")
