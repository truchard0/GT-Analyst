"""Capex-boom analog engine (Path-engine style: replay real history, every % a count).
Pulls annual capex from SEC XBRL companyfacts for capex-heavy US filers, finds boom states
(two straight years of >= +40% capex growth, capex >= $1B), replays the next 4 years from the
2026 AI capex base ($946B, hyperscalers + neoclouds) and counts paths per 2030 scenario bucket.
    python capex_analog.py <cache_dir> <out_json>"""
import json
import os
import random
import sys
import time
import urllib.request

CACHE, OUT = sys.argv[1], sys.argv[2]
os.makedirs(CACHE, exist_ok=True)
UA = {"User-Agent": "capex-analog-study research@example.com"}
TICKERS = """MSFT GOOGL AMZN META ORCL AAPL IBM NFLX
MU INTC NVDA AMD TXN GFS WDC STX LRCX AMAT KLAC ON ADI QCOM
XOM CVX COP OXY EOG DVN APA HES FANG CTRA RRC SWN AR EQT CHK MRO MUR OVV CNX CRK
SLB HAL BKR NOV
T VZ TMUS CHTR CMCSA LUMN DISH FYBR
TSLA RIVN LCID F GM
MARA RIOT CLSK
FCX NEM AA CLF X NUE
LNG
EQIX DLR AMT CCI
FSLR ENPH
DAL UAL AAL LUV
UNP CSX NSC
NEE DUK SO D AEP EXC""".split()
CONCEPTS = ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets",
            "PaymentsToAcquireOilAndGasPropertyAndEquipment", "PaymentsToExploreAndDevelopOilAndGasProperties",
            "PaymentsToAcquireOilAndGasProperty", "PaymentsForCapitalImprovements",
            "PaymentsToAcquireOtherPropertyPlantAndEquipment"]


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 100:
        return json.load(open(path))
    req = urllib.request.Request(url, headers=UA)
    data = urllib.request.urlopen(req, timeout=60).read()
    open(path, "wb").write(data)
    time.sleep(0.15)
    return json.loads(data)


tick = get("https://www.sec.gov/files/company_tickers.json", os.path.join(CACHE, "tickers.json"))
cik = {v["ticker"]: int(v["cik_str"]) for v in tick.values()}


def annual(tkr):
    c = cik.get(tkr)
    if not c:
        return None
    try:
        f = get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json", os.path.join(CACHE, f"{tkr}.json"))
    except Exception as e:  # noqa: BLE001
        print("skip", tkr, e)
        return None
    g = f.get("facts", {}).get("us-gaap", {})
    best = {}
    for con in CONCEPTS:
        rows = g.get(con, {}).get("units", {}).get("USD", [])
        ser = {}
        for r in rows:
            if r.get("form") not in ("10-K", "10-K/A") or "start" not in r:
                continue
            d = (time.mktime(time.strptime(r["end"], "%Y-%m-%d")) - time.mktime(time.strptime(r["start"], "%Y-%m-%d"))) / 86400
            if not 350 <= d <= 380:
                continue
            ser[int(r["end"][:4])] = r["val"]
        for y, v in ser.items():  # per year take the largest capex concept (E&P split concepts)
            best[y] = max(best.get(y, 0), v)
    ys = sorted(best)
    return {y: best[y] for y in ys if best[y] > 0}


BASE = 946.0
EDGES = [("Bust", 0, 1100), ("Digestion", 1100, 1550), ("Grind higher", 1550, 2150),
         ("Pause, then reload", 2150, 2750), ("Arms race", 2750, 1e9)]
wins = []
for t in TICKERS:
    s = annual(t)
    if not s:
        continue
    for y in s:
        if all(k in s for k in (y - 2, y - 1, y, y + 1, y + 2, y + 3, y + 4)):
            g1, g2 = s[y - 1] / s[y - 2] - 1, s[y] / s[y - 1] - 1
            if g1 >= 0.40 and g2 >= 0.40 and s[y] >= 1e9:
                path = [round(BASE * s[y + k] / s[y], 1) for k in range(1, 5)]
                wins.append({"tkr": t, "year": y, "g": [round(g1, 2), round(g2, 2)], "path": path})
print(len(wins), "boom windows from", len({w["tkr"] for w in wins}), "companies")
w_by = {}
for w in wins:
    w_by[w["tkr"]] = w_by.get(w["tkr"], 0) + 1


def bucket(v):
    return next(n for n, lo, hi in EDGES if lo <= v < hi)


def odds(ws):
    tot = {n: 0.0 for n, _, _ in EDGES}
    for w in ws:
        tot[bucket(w["path"][3])] += 1.0 / w_by[w["tkr"]]
    s = sum(tot.values())
    return {k: v / s for k, v in tot.items()}


main = odds(wins)
# company-block bootstrap, 4,000 resamples
rnd = random.Random(7)
cos = sorted(w_by)
boot = {n: [] for n, _, _ in EDGES}
for _ in range(4000):
    pick = [rnd.choice(cos) for _ in cos]
    ws = [w for c in pick for w in wins if w["tkr"] == c]
    o = odds(ws)
    for k in boot:
        boot[k].append(o[k])
ci = {k: (sorted(v)[200], sorted(v)[3800]) for k, v in boot.items()}
# shape facts
top27 = sum(1 for w in wins if w["path"][0] >= max(w["path"])) / len(wins)
fall28 = sum(1 for w in wins if w["path"][1] < w["path"][0]) / len(wins)
med = [sorted(w["path"][k] for w in wins)[len(wins) // 2] for k in range(4)]
wavg = [sum(w["path"][k] / w_by[w["tkr"]] for w in wins) / len(w_by) for k in range(4)]
res = {"n_windows": len(wins), "n_companies": len(w_by), "odds": main, "ci90": ci,
       "share_2027_is_high": top27, "share_2028_below_2027": fall28, "median_path_27_30": med,
       "weighted_mean_path_27_30": wavg, "windows": wins}
json.dump(res, open(OUT, "w"), indent=1)
for k in main:
    print(f"{k:20s} {main[k]:6.1%}  90% {ci[k][0]:.0%}-{ci[k][1]:.0%}")
print("2027 is the high:", f"{top27:.0%}", " 2028 below 2027:", f"{fall28:.0%}")
print("median path 2027-30:", med)
print("co-weighted mean path:", [round(x) for x in wavg])
for w in sorted(wins, key=lambda w: (w["tkr"], w["year"])):
    print(w["tkr"], w["year"], w["g"], w["path"], bucket(w["path"][3]))
