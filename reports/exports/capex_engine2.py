"""Capex-boom engine v2: regime-weighted replay of real company capex booms (SEC XBRL, cached by capex_analog.py).
Boom state = two straight years of >= +30% capex growth, capex >= $1B. Each boom's next 4 years are replayed from the
2026 AI base ($946B). Weight = similarity to today on 3 features (growth y-1, growth y, capex / operating cash flow),
company-normalized. Odds = weighted share of 2030 levels in each scenario bucket.
    python capex_engine2.py <cache_dir> <out_json>"""
import json
import math
import os
import random
import sys
import time

CACHE, OUT = sys.argv[1], sys.argv[2]
CAPEX = ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets",
         "PaymentsToAcquireOilAndGasPropertyAndEquipment", "PaymentsToExploreAndDevelopOilAndGasProperties",
         "PaymentsToAcquireOilAndGasProperty", "PaymentsForCapitalImprovements",
         "PaymentsToAcquireOtherPropertyPlantAndEquipment"]
OCF = ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]
TODAY = {"g1": 0.65, "g2": 0.69, "r": 0.94}   # 2025 and 2026 growth (hyperscalers + neoclouds), capex / OCF last 4 qtrs
BW = {"g": 0.35, "r": 0.30}
BASE = 946.0
EDGES = [("Bust", 0, 1100), ("Digestion", 1100, 1550), ("Grind higher", 1550, 2150),
         ("Pause, then reload", 2150, 2750), ("Arms race", 2750, 1e9)]


def series(g, names):
    best = {}
    for con in names:
        for r in g.get(con, {}).get("units", {}).get("USD", []):
            if r.get("form") not in ("10-K", "10-K/A") or "start" not in r:
                continue
            d = (time.mktime(time.strptime(r["end"], "%Y-%m-%d")) - time.mktime(time.strptime(r["start"], "%Y-%m-%d"))) / 86400
            if 350 <= d <= 380:
                y = int(r["end"][:4])
                best[y] = max(best.get(y, -1e18), r["val"])
    return best


wins = []
for fn in sorted(os.listdir(CACHE)):
    if fn == "tickers.json" or not fn.endswith(".json"):
        continue
    t = fn[:-5]
    g = json.load(open(os.path.join(CACHE, fn))).get("facts", {}).get("us-gaap", {})
    cx, of = series(g, CAPEX), series(g, OCF)
    for y in cx:
        if all(k in cx and cx[k] > 0 for k in range(y - 2, y + 5)):
            g1, g2 = cx[y - 1] / cx[y - 2] - 1, cx[y] / cx[y - 1] - 1
            if g1 >= 0.30 and g2 >= 0.30 and cx[y] >= 1e9:
                r = cx[y] / of[y] if of.get(y, 0) > 0 else 3.0
                d2 = ((math.log1p(g1) - math.log1p(TODAY["g1"])) / BW["g"]) ** 2 + \
                     ((math.log1p(g2) - math.log1p(TODAY["g2"])) / BW["g"]) ** 2 + ((min(r, 3) - TODAY["r"]) / BW["r"]) ** 2
                wins.append({"tkr": t, "year": y, "g": [round(g1, 2), round(g2, 2)], "capex_ocf": round(r, 2),
                             "sim": math.exp(-0.5 * d2), "path": [round(BASE * cx[y + k] / cx[y], 1) for k in range(1, 5)]})


def bucket(v):
    return next(n for n, lo, hi in EDGES if lo <= v < hi)


def odds(ws, use_sim=True):
    by = {}
    for w in ws:
        by.setdefault(w["tkr"], []).append(w)
    tot = {n: 0.0 for n, _, _ in EDGES}
    path = [0.0] * 4
    s_all = 0.0
    for c, lst in by.items():
        ws_c = [(w["sim"] if use_sim else 1.0) for w in lst]
        sc = sum(ws_c) or 1e-12
        cw = (sum(ws_c) / len(ws_c)) if use_sim else 1.0   # company weight = its mean similarity
        for w, x in zip(lst, ws_c):
            k = cw * x / sc
            tot[bucket(w["path"][3])] += k
            for i in range(4):
                path[i] += k * w["path"][i]
            s_all += k
    return {k: v / s_all for k, v in tot.items()}, [p / s_all for p in path]


plain, _ = odds(wins, use_sim=False)
main, mpath = odds(wins)
sims = [w["sim"] for w in wins]
ess = sum(sims) ** 2 / sum(s * s for s in sims)
rnd = random.Random(11)
cos = sorted({w["tkr"] for w in wins})
boot = {n: [] for n, _, _ in EDGES}
for _ in range(4000):
    pick = [rnd.choice(cos) for _ in cos]
    ws = [dict(w, tkr=f"{w['tkr']}#{i}") for i, c in enumerate(pick) for w in wins if w["tkr"] == c]
    o, _ = odds(ws)
    for k in boot:
        boot[k].append(o[k])
ci = {k: (sorted(v)[200], sorted(v)[3800]) for k, v in boot.items()}
res = {"n_windows": len(wins), "n_companies": len(cos), "eff_n": ess, "odds_weighted": main, "odds_plain": plain,
       "ci90": ci, "weighted_path_27_30": mpath, "today": TODAY, "bandwidth": BW, "windows": wins}
json.dump(res, open(OUT, "w"), indent=1)
print(len(wins), "windows,", len(cos), "companies, effective n", round(ess, 1))
for k in main:
    print(f"{k:20s} weighted {main[k]:6.1%}  (90% {ci[k][0]:.0%}-{ci[k][1]:.0%})   plain {plain[k]:6.1%}")
print("weighted path 2027-30:", [round(x) for x in mpath])
for w in sorted(wins, key=lambda w: -w["sim"])[:25]:
    print(f"{w['tkr']:5s} {w['year']} g {w['g']} capex/ocf {w['capex_ocf']:.2f} sim {w['sim']:.3f} {w['path']} {bucket(w['path'][3])}")
