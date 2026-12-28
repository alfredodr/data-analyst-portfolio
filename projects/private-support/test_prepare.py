"""Hand-checked figures for the dashboard tables. Usage: python test_prepare.py"""
import pandas as pd

from prepare import HERE, build, giving_day, money, ordinal

data = pd.read_csv(HERE / "private_support.csv")
trend, kpis = build(data)
k = kpis.set_index(["University", "Measure", "Headline"])
miami = lambda head, measure="Total dollars": tuple(k.loc[("University of Miami", measure, head), ["Value", "Note"]])
m = trend[(trend["University"] == "University of Miami") & (trend["Measure"] == "Total dollars")]
day = giving_day(data).set_index("Event")

tests = {
    "39 universities, 14 years, no gaps": data.groupby("University")["Start year"].nunique().eq(14).sum() == 39 and len(data) == 546,
    "average of each period": miami("Average per year, early 2020s") == ("$263M", "Early 2010s: $188M"),
    "growth against the median": miami("Growth between those periods") == ("40%", "Median of all 39: 42%"),
    "latest year": miami("Latest year, 2023-24") == ("$322M", "+13% from the year before"),
    "rank now and before": miami("Rank of 39 universities") == ("23rd", "Early 2010s: 20th"),
    "per student rank and average": (miami("Rank of 39 universities", "Per student")[0], miami("Average per year, early 2020s", "Per student")[0]) == ("27th", "$14.3K"),
    "five of 13 changes were a third or more": (m["Change size"] == "A third or more").sum() == 5 and m["Change"].notna().sum() == 13,
    "Giving Day share": list(day["Share label"]) == ["0.5%", "0.7%", "0.5%", "1.1%+", ""],
    "saved files are up to date": all(
        (HERE / f"{n}.csv").read_text(encoding="utf-8") == t.to_csv(index=False, lineterminator="\n")
        for n, t in {"support_by_year": trend, "headlines": kpis, "giving_day": giving_day(data)}.items()),
    "money and rank text": (money(1.884e9), money(14338), ordinal(11), ordinal(22)) == ("$1.88B", "$14.3K", "11th", "22nd"),
}
for name, ok in tests.items():
    print("pass" if ok else "FAIL", "-", name)
raise SystemExit(0 if all(tests.values()) else 1)
