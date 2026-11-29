"""Present-moment actor engine for AI capex 2027-2030 (hyperscalers + neoclouds, $B).
Each year: hyperscaler capex = min(what demand wants, what cash + bonds can fund, what power can energize).
Neoclouds ride demand but break on credit. Outside money (governments, self-built power, refresh, physical AI,
agentic, orbital) arrives per actor with its own odds. 200,000 simulated paths; every % is a count.
    python capex_actor_engine.py <out_json>"""
import json
import sys

import numpy as np

N = 200_000
rng = np.random.default_rng(20261128)
OUT = sys.argv[1]
YEARS = [2027, 2028, 2029, 2030]

# ---------- inputs (present moment) ----------
HS0, NEO0 = 800.0, 146.0          # 2026 hyperscaler capex, neoclouds (MS $946B total)
OCF0 = 714.0 * 1.10               # 5 biggest: $714B OCF last 4 qtrs -> ~2026 full year
I = {
    "demand_2027": (0.38, 0.10),       # 2027 hyperscaler consensus $1.1T = +38%
    "demand_fade": (0.35, 0.85),       # each later year keeps this share of the prior year's desired growth
    "shock_p": 0.10,                   # yearly odds of a demand shock (lab can't pay, revenue miss, efficiency shock)
    "shock_g": (-0.22, 0.10),          # desired growth in a shock year
    "ocf_g": (0.20, 0.10),             # big-5 OCF growth / yr, MEASURED from 10-K cash-flow statements (MSFT GOOGL AMZN META ORCL):
                                       # 2015-25 +21%/yr, 2020-25 +19%/yr, yearly sd ~11 pts, worst year 2022 0% (was a 14% guess)
    "capex_ocf_max": (0.95, 1.10),     # most capex can reach vs OCF (94% today, Amazon / Oracle above 100%)
    "bonds": (120.0, 300.0),           # AI bond issuance the market absorbs per yr, $B
    "power": {2027: (0.30, 0.10), 2028: (-0.04, 0.08), 2029: (0.38, 0.10), 2030: (0.25, 0.10)},  # MS capacity adds -4% 2028, +38% 2029
    "pause_g": 0.10,                   # 2028 growth at or below this = a pause (2027 runs ~+38%; Ren's own pause path is +7%)
    "chip_share": 0.55,                # share of capex that is chips / servers (can still flow into existing sites)
    "memory_defl": {2027: (0.00, 0.05), 2028: (0.00, 0.04)},  # NAND / DRAM falling in 2027: same compute, fewer dollars
    "neo_g": (0.30, 0.12), "neo_shock_g": (-0.45, 0.15),
    # outside money, full yearly size by 2030, odds, ramp 2028/2029/2030
    "state": {"US": (75, 0.35), "Gulf": (75, 0.40), "Europe": (40, 0.25), "Asia ex-China": (60, 0.30)},
    "self_power": (100, 0.45), "refresh": (200, 0.50), "physical": (75, 0.60), "agentic": (50, 0.60), "orbital": (25, 0.20),
    "ramp": {2027: 0.0, 2028: 0.25, 2029: 0.60, 2030: 1.0},
    # spenders outside the $946B base; only their GROWTH above the 2026 level is added (2026 stays at MS $946B)
    # self_build: xAI (AI capex $7.7B Q1 -> $15.8B Q2 2026, SpaceX filing), Tesla, Apple (~$14B); funding dries up after a shock
    # enterprise: companies buying their own AI servers (IDC AI infrastructure 2026 $521B, mostly cloud); halved after a shock
    "self_build": (100, 0.50), "enterprise": (100, 0.50),
    "ramp_new": {2027: 0.25, 2028: 0.35, 2029: 0.65, 2030: 1.0},   # already spending, so growth starts 2027; 2028 power wall slows them too
    "hormuz_p": 0.10,                  # Gulf leg delayed a year by a Hormuz escalation
    "carry": 0.70,                     # share of power- or cash-blocked spend that is deferred, not cancelled
}
if len(sys.argv) > 2:                  # sensitivity: JSON overrides, e.g. '{"shock_p": 0.05}'
    I.update(json.loads(sys.argv[2]))


def u(lo, hi):
    return rng.uniform(lo, hi, N)


def nrm(m, s):
    return rng.normal(m, s, N)


hs = np.full(N, HS0)
neo = np.full(N, NEO0)
ocf = np.full(N, OCF0)
cap_ratio = u(*I["capex_ocf_max"])
fade = u(*I["demand_fade"])
g_want = nrm(*I["demand_2027"])
build_room = np.full(N, HS0 * (1 - I["chip_share"]))   # construction-side spend the power supply can energize
legs = {k: rng.random(N) < p for k, (_, p) in I["state"].items()}
gulf_delay = rng.random(N) < I["hormuz_p"]
other = {k: rng.random(N) < I[k][1] for k in ("self_power", "refresh", "physical", "agentic", "orbital", "self_build", "enterprise")}
shocked = np.zeros(N, bool)
desired = np.full(N, HS0)
carry = np.zeros(N)
path = []
binds = {y: {"demand": 0, "cash": 0, "power": 0} for y in YEARS}
for y in YEARS:
    shock = rng.random(N) < I["shock_p"]
    shocked |= shock
    if y > 2027:
        g_want = np.where(shock, nrm(*I["shock_g"]), np.where(shocked, g_want * 0.5, g_want * fade))
    else:
        g_want = np.where(shock, nrm(*I["shock_g"]), g_want)
    desired = desired * (1 + g_want)                      # what demand asks for, independent of what got built
    carry = np.where(shocked, 0.0, carry)                 # a shock cancels the backlog
    want = desired + carry
    ocf = ocf * (1 + nrm(*I["ocf_g"]))
    cash = ocf * cap_ratio + u(*I["bonds"])
    pg = nrm(*I["power"][y])
    sp = other["self_power"] & (y >= 2029)
    pg = pg + np.where(sp, 0.08, 0.0)                     # own plants add room
    build_room = build_room * (1 + pg)
    pw = build_room / (1 - I["chip_share"]) + 0.10 * hs      # capex the new power supports + densifying existing sites
    new = np.minimum(np.minimum(want, cash), pw)
    b = np.argmin(np.vstack([want, cash, pw]), axis=0)
    for i, k in enumerate(("demand", "cash", "power")):
        binds[y][k] = float((b == i).mean())
    if y in I["memory_defl"]:
        new = new * (1 - np.clip(nrm(*I["memory_defl"][y]), 0, None))
    carry = I["carry"] * np.maximum(want - new, 0.0)      # blocked spend that rolls into next year
    hs = new
    neo = neo * (1 + np.where(shock | (shocked & (rng.random(N) < 0.3)), nrm(*I["neo_shock_g"]), nrm(*I["neo_g"]) * np.where(y >= 2028, 0.7, 1.0)))
    r = I["ramp"][y]
    outside = np.zeros(N)
    for k, (size, _) in I["state"].items():
        rk = np.where(gulf_delay, I["ramp"].get(y - 1, 0.0), r) if k == "Gulf" else r
        outside += np.where(legs[k], size * rk, 0.0)
    for k in ("self_power", "physical", "agentic", "orbital"):
        outside += np.where(other[k], I[k][0] * r, 0.0)
    outside += np.where(other["refresh"] & ~shocked, I["refresh"][0] * (r if y >= 2029 else 0.0), 0.0)
    rn = I["ramp_new"][y]
    outside += np.where(other["self_build"] & ~shocked, I["self_build"][0] * rn, 0.0)
    outside += np.where(other["enterprise"], I["enterprise"][0] * rn * np.where(shocked, 0.5, 1.0), 0.0)
    path.append(hs + neo + outside)
P = np.vstack(path).T            # N x 4, $B
y27, y28, y29, y30 = P.T
g28 = y28 / y27 - 1
# scenarios by SHAPE (the engine reports each one's own 2030 level)
bust = (y30 < 1.1 * (HS0 + NEO0)) | (y28 < 0.85 * y27)
dig = ~bust & (y30 <= 1.15 * y27)                                   # stalls around the 2027 level
pause = ~bust & ~dig & (g28 <= I["pause_g"]) & (y30 >= 1.35 * y28)  # flat 2028, then re-accelerates
arms = ~bust & ~dig & ~pause & (y30 >= (HS0 + NEO0) * 1.25 ** 4)    # no pause, 25%+ a year to 2030
grind = ~bust & ~dig & ~pause & ~arms
paused = g28 <= I["pause_g"]
print("paused in 2028:", f"{paused.mean():.1%}")
for nm, m in [("Pause, then reload", pause), ("Grind higher", grind), ("Digestion", dig), ("Bust", bust), ("Arms race", arms)]:
    print(f"  of paused -> {nm:20s} {(m & paused).sum() / paused.sum():6.1%}   | of not paused {(m & ~paused).sum() / (~paused).sum():6.1%}")
weak = paused & grind
rel = y30 / y28
print("paused->grind: median 2030/2028", round(float(np.median(rel[weak])), 2), " paused->pause:", round(float(np.median(rel[pause])), 2))
print("paused->grind median 2028 growth", round(float(np.median(g28[weak])), 3), " 2030", round(float(np.median(y30[weak]))))
odds = {"Arms race": arms.mean(), "Pause, then reload": pause.mean(), "Grind higher": grind.mean(),
        "Digestion": dig.mean(), "Bust": bust.mean()}
facts = {
    "p_2028_paused": float((g28 <= I["pause_g"]).mean()),
    "p_2027_is_high": float((y27 >= P.max(axis=1) - 1e-9).mean()),
    "p_2030_ge_2500": float((y30 >= 2500).mean()),
    "p_top_by_2027": float((np.maximum(np.maximum(y28, y29), y30) <= np.maximum(y27, HS0 + NEO0)).mean()),  # 2026 or 2027 is the dollar top
    "p_2030_above_2028": float((y30 > y28).mean()),
    "p_2028_below_2027": float((y28 < y27).mean()),
    "scenario_odds_exact": {},
    "median": [float(np.median(c)) for c in P.T],
    "mean": [float(c.mean()) for c in P.T],
    "p10": [float(np.percentile(c, 10)) for c in P.T], "p90": [float(np.percentile(c, 90)) for c in P.T],
    "binding_constraint_share": binds,
}
# scenario medians
med = {k: [float(np.median(P[m, i])) for i in range(4)] for k, m in
       [("Arms race", arms), ("Pause, then reload", pause), ("Grind higher", grind), ("Digestion", dig), ("Bust", bust)]}
json.dump({"inputs": {k: (v if not isinstance(v, dict) else {str(a): b for a, b in v.items()}) for k, v in I.items()},
           "odds": odds, "facts": facts, "scenario_median_paths": med}, open(OUT, "w"), indent=1, default=float)
for k, v in odds.items():
    print(f"{k:20s} {v:6.1%}   median path {[round(x) for x in med[k]]}")
print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in facts.items() if k != "binding_constraint_share"})
for y in YEARS:
    print(y, "binding:", {k: f"{v:.0%}" for k, v in binds[y].items()})
# ---------- 2030 build-up by scenario (means, $B; hs/neo/outside are the 2030 values left by the loop) ----------
if "--parts" in sys.argv:
    # 2030 contribution of each outside leg (Gulf at the 2029 ramp when delayed by Hormuz)
    st = sum(np.where(legs[k], I["state"][k][0] * (np.where(gulf_delay, I["ramp"][2029], 1.0) if k == "Gulf" else 1.0), 0.0)
             for k in I["state"])
    leg = {"Self-builders": np.where(other["self_build"] & ~shocked, I["self_build"][0], 0.0),
           "Enterprise": np.where(other["enterprise"], I["enterprise"][0] * np.where(shocked, 0.5, 1.0), 0.0),
           "State money": st, "Fleet refresh": np.where(other["refresh"] & ~shocked, I["refresh"][0], 0.0)}
    for k in I["state"]:                                   # each region on its own, same Hormuz rule
        leg["State " + k] = np.where(legs[k], I["state"][k][0] * (np.where(gulf_delay, I["ramp"][2029], 1.0) if k == "Gulf" else 1.0), 0.0)
    for k, nm in [("self_power", "Self-built power"), ("physical", "Physical AI"), ("agentic", "Agentic AI"), ("orbital", "Orbital")]:
        leg[nm] = np.where(other[k], I[k][0], 0.0)
    parts = {}
    for nm, m in [("Arms race", arms), ("Pause, then reload", pause), ("Grind higher", grind)]:
        parts[nm] = {"total": float(y30[m].mean()), "Hyperscalers": float(hs[m].mean()), "Neoclouds": float(neo[m].mean()),
                     **{k: float(v[m].mean()) for k, v in leg.items()},
                     "cap_cash": float(cash[m].mean()), "cap_power": float(pw[m].mean()), "want": float(want[m].mean())}
        print(nm, {k: round(v) for k, v in parts[nm].items()})
    json.dump(parts, open(OUT.replace(".json", "_parts.json"), "w"), indent=1)
    print("arms bar 2030 >=", round((HS0 + NEO0) * 1.25 ** 4))
