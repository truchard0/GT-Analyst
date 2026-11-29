import json, sys
from datetime import date
N = {"0000789019": ("MSFT", 6, 1), "0001652044": ("GOOGL", 12, 0), "0001018724": ("AMZN", 12, 0), "0001326801": ("META", 12, 0), "0001341439": ("ORCL", 5, 1)}
tot = {}
for cik, (nm, m, shift) in N.items():
    for r in json.load(open(f"ocf_{cik}.json"))["units"]["USD"]:
        s, e = date.fromisoformat(r["start"]), date.fromisoformat(r["end"])
        if 350 <= (e - s).days <= 380 and e.month == m:
            tot.setdefault(e.year - shift, {})[nm] = r["val"] / 1e9
prev = None
for y in sorted(tot):
    if len(tot[y]) == 5 and y >= 2015:
        s = sum(tot[y].values())
        print(y, round(s), "" if prev is None else f"{s / prev - 1:+.0%}", {k: round(v) for k, v in tot[y].items()})
        prev = s
