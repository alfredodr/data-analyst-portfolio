"""Prepare the three tables behind the Tableau dashboard, from public data. Usage: python prepare.py

Source: IPEDS finance and enrollment surveys, through the Urban Institute Education Data Portal.
Private support means private gifts, grants and contracts, so it is not donations alone.
Peers: 39 private nonprofit universities with very high research activity. Dollars are not adjusted for inflation.
"""
import pathlib

import pandas as pd

HERE = pathlib.Path(__file__).parent
FIRST, LAST = range(2010, 2015), range(2019, 2024)      # start years of the two five-year periods


def money(v):
    for size, mark, digits in ((1e9, "B", 2), (1e6, "M", 0), (1e3, "K", 1)):
        if abs(v) >= size:
            return f"${v / size:.{digits}f}{mark}"
    return f"${v:.0f}"


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def period(df, years, per_student):
    """Average per year. Per student is all dollars divided by all students in the period."""
    s = df[df["Start year"].isin(years)].groupby("University")[["Private support", "Students (FTE)"]].sum()
    return s["Private support"] / (s["Students (FTE)"] if per_student else len(years))


def build(df):
    trend, kpis = [], []
    for measure in ("Total dollars", "Per student"):
        per_student = measure == "Per student"
        t = df.sort_values(["University", "Start year"]).copy()
        t["Support"] = t["Private support"] / (t["Students (FTE)"] if per_student else 1)
        years = t.groupby("Start year")["Support"]
        t["Peer low"], t["Peer median"], t["Peer high"] = (years.transform("quantile", q) for q in (.25, .5, .75))
        t["Change"] = t.groupby("University")["Support"].pct_change()
        t["Change size"] = t["Change"].abs().ge(1 / 3).map({True: "A third or more", False: "Smaller"})
        first, last = period(df, FIRST, per_student), period(df, LAST, per_student)
        growth = last / first - 1
        rank, was = (s.rank(ascending=False, method="min").astype(int) for s in (last, first))
        for name, s in {"First average": first, "Last average": last, "Growth": growth, "Rank": rank}.items():
            t[name] = t["University"].map(s)
        t["Measure"] = measure
        trend.append(t)
        for u, g in t.groupby("University"):
            latest, before = g["Support"].iloc[-1], g["Support"].iloc[-2]
            kpis += [(u, measure, *row) for row in (
                ("Average per year, early 2020s", money(last[u]), f"Early 2010s: {money(first[u])}"),
                ("Growth between those periods", f"{growth[u]:.0%}", f"Median of all 39: {growth.median():.0%}"),
                ("Latest year, 2023-24", money(latest), f"{latest / before - 1:+.0%} from the year before"),
                ("Rank of 39 universities", ordinal(rank[u]), f"Early 2010s: {ordinal(was[u])}"))]
    columns = ["University", "Measure", "Academic year", "Support", "Peer low", "Peer median", "Peer high",
               "Change", "Change size", "First average", "Last average", "Growth", "Rank"]
    return (pd.concat(trend)[columns].round(4),
            pd.DataFrame(kpis, columns=["University", "Measure", "Headline", "Value", "Note"]))


def giving_day(df):
    """Giving Day dollars as a share of the university's private support in the same academic year."""
    miami = df[df["University"] == "University of Miami"].set_index("Academic year")["Private support"]
    rows = [("2019 Spring", 1578160, "", 2415, "", "2018-19"), ("2020 Fall", 1517372, "", 2432, "", "2020-21"),
            ("2021 Fall", 1229705, "", 2070, "+", "2021-22"), ("2022 Fall", 3200000, "+", 3200, "+", "2022-23"),
            ("2026 Spring", 5300000, "+", 4100, "+", None)]          # federal data stops at 2023-24
    out = []
    for event, dollars, more, donors, more_donors, year in rows:
        share = dollars / miami[year] if year else None
        out.append((event, dollars, money(dollars) if dollars >= 1e9 else f"${dollars / 1e6:.2f}M".replace("0M", "M") + more,
                    donors, f"{donors:,}{more_donors}", share, f"{share:.1%}{more}" if year else ""))
    return pd.DataFrame(out, columns=["Event", "Dollars", "Dollars label", "Donors", "Donors label", "Share", "Share label"])


if __name__ == "__main__":
    data = pd.read_csv(HERE / "private_support.csv")
    trend, kpis = build(data)
    for name, table in {"support_by_year": trend, "headlines": kpis, "giving_day": giving_day(data)}.items():
        table.to_csv(HERE / f"{name}.csv", index=False, lineterminator="\n")
        print(name, len(table), "rows")
