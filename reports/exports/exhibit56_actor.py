"""Ren's Exhibits 5 (bull bridge) and 6 (five paths) on the actor engine (capex_actor_engine.py, bonds 350-650,
2028 power -4%, pause = 2028 growth <= 10%), Ren's own style.
    python exhibit56_actor.py <out_dir> <engine_json> <parts_json>"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

OUT = sys.argv[1]
ENG = json.load(open(sys.argv[2]))
PARTS = json.load(open(sys.argv[3]))
SANS, SERIF = "DejaVu Sans", "DejaVu Serif"
INK, MUTE, GRID = "#000000", "#6b6f76", "#d9dce0"
BLUE, NAVY, GREY, GREEN, RED, DGREY = "#2554e6", "#071c2c", "#c4c8ce", "#0b7a3b", "#a51c1c", "#8a9099"
BOX = "#edf1fc"
ODDS = {k: round(v * 100) for k, v in ENG["odds"].items()}
P25 = round(ENG["facts"]["p_2030_ge_2500"] * 100)
MED30 = ENG["facts"]["median"][3] / 1000


def frame(ex, title, sub, h_in):
    fig = plt.figure(figsize=(11, h_in), dpi=200)
    fig.patch.set_facecolor("white")
    H = h_in
    y = lambda inch: 1 - inch / H  # noqa: E731
    fig.text(0.04, y(0.42), f"Exhibit {ex}", fontsize=11, fontweight="bold", family=SANS, color=INK)
    fig.text(0.04, y(0.55), title, fontsize=22, family=SERIF, color=INK, va="top", linespacing=1.15)
    fig.text(0.04, y(1.62), sub, fontsize=12.5, family=SANS, color=MUTE)
    return fig, y


def footer(fig, y, box_in, box_txt, note_in, note, src):
    ax = fig.add_axes([0, 0, 1, 1], zorder=-1)
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    b0 = y(box_in + 0.4)
    ax.add_patch(FancyBboxPatch((0.058, b0), 0.884, y(box_in) - b0, boxstyle="round,pad=0,rounding_size=0.004",
                                fc=BOX, ec="none"))
    fig.text(0.072, (b0 + y(box_in)) / 2, box_txt, fontsize=11, family=SANS, color="#333a44", va="center")
    fig.text(0.04, y(note_in), note, fontsize=9.6, family=SANS, color=MUTE, va="top", linespacing=1.5)
    fig.text(0.04, src[1], src[0], fontsize=9.6, family=SANS, color=MUTE, va="top")
    fig.text(0.96, src[1], "Ren ⚡", fontsize=14, family=[SERIF, "Segoe UI Emoji", "Segoe UI Symbol"], color=INK, ha="right", va="top")


# ---------- Exhibit 5: Arms race bridge, 2026 -> 2030 ----------
A = PARTS["Arms race"]
r = {k: round(v) for k, v in A.items()}
STEPS = [("2026 base", "Morgan Stanley", 946, "base"),
         ("Hyperscalers", "Own growth", r["Hyperscalers"] - 800, "add"),
         ("Neoclouds", "Credit-led", r["Neoclouds"] - 146, "add"),
         ("Self-builders", "xAI, Tesla", r["Self-builders"], "add"),
         ("Enterprise", "Own servers", r["Enterprise"], "add"),
         ("State", "4 regions", r["State money"], "add"),
         ("Refresh", "Old GPUs", r["Fleet refresh"], "add"),
         ("Own power", "Own plants", r["Self-built power"], "add"),
         ("Physical AI", "Robots", r["Physical AI"], "add"),
         ("Agentic AI", "Agents", r["Agentic AI"], "add"),
         ("Orbital", "Space", r["Orbital"], "add")]
tot = sum(s[2] for s in STEPS)
STEPS.append(("2030", "Arms race", tot, "total"))
outside = tot - r["Hyperscalers"] - r["Neoclouds"]
fig, y = frame(5, f"In the bull case, the hyperscalers' own spending does most of the\nwork. Everyone else together adds about ${outside}B by 2030",
               f"Arms race (engine odds {ODDS['Arms race']}%): average 2030 build-up across its paths, $B. Each outside leg counted at its own odds", 8.4)
ax = fig.add_axes([0.04, 0.36, 0.92, 0.42])
run = 0
for i, (name, sub, v, kind) in enumerate(STEPS):
    if kind == "base":
        ax.bar(i, v, 0.62, color=GREY)
        lab, top = f"${v:,}B", v
        run = v
    elif kind == "total":
        ax.bar(i, v, 0.62, color=NAVY)
        lab, top = f"${v:,}B", v
    else:
        ax.bar(i, v, 0.62, bottom=run, color=BLUE)
        lab, top = f"+${v:,}B", run + v
        run += v
    if i < len(STEPS) - 1:
        ax.plot([i + 0.31, i + 0.69], [run, run], color="#9aa0a8", lw=1)
    ax.text(i, top + 25, lab, ha="center", va="bottom", fontsize=11, fontweight="bold", family=SANS, color=INK)
    ax.text(i, -0.035, name, ha="center", va="top", fontsize=8.8, fontweight="bold", family=SANS, color=INK, transform=ax.get_xaxis_transform())
    ax.text(i, -0.095, sub, ha="center", va="top", fontsize=7.6, family=SANS, color=MUTE, transform=ax.get_xaxis_transform())
ax.set_xlim(-0.6, len(STEPS) - 0.4)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#9aa0a8")
ax.set_yticks([])
ax.set_xticks([])
ax.set_ylim(0, 2850)
footer(fig, y, 6.18,
       f"Odds of $2.5T or more by 2030: {P25}%. Hyperscalers want ~${A['want'] / 1000:.1f}T in 2030; cash flow plus bonds caps them near ${A['cap_cash'] / 1000:.1f}T.",
       6.8,
       "Note: Bars are averages over the engine's Arms race paths (no 2028 pause, 25%+ a year), so outside legs show their odds-weighted size.\n"
       "Full yearly sizes if they all land: self-builders +$100B and enterprise +$100B (growth above their 2026 level only), state money $250B,\n"
       "refresh $200B, own power $100B, physical AI $75B, agentic AI $50B, orbital $25B. A demand shock stops refresh and self-builders and halves\n"
       "enterprise; a Hormuz flare delays the Gulf a year. China is left out.",
       ("Source: Morgan Stanley; company filings; announced state programs; Ren actor engine (200,000 paths)", 1 - 7.9 / 8.4))
fig.savefig(os.path.join(OUT, "20261129_ren_exhibit5_v5.png"), facecolor="white")
plt.close(fig)

# ---------- Exhibit 6: five paths (each scenario's median path) ----------
YRS = ["2025", "2026", "2027E", "2028E", "2029E", "2030E"]
M = {k: [0.47, 0.946] + [round(x / 1000, 2) for x in v] for k, v in ENG["scenario_median_paths"].items()}
PATHS = [("Arms race", GREEN), ("Pause, then reload", BLUE), ("Grind higher", NAVY), ("Digestion", DGREY), ("Bust", RED)]
fmt = lambda x: (lambda t: t[:-1] if t.endswith("0") else t)(f"{x:.2f}")  # noqa: E731
LABY = [2.80, 2.33, 1.86, 1.30, 0.82]
fig, y = frame(6, "Five ways this plays out. The likeliest is a 2028 power stall,\nthen a 2029 reload as new grid capacity lands",
               "AI capex: hyperscalers, neoclouds and outside money, $T. Median path of each scenario; actor-engine odds", 8.25)
ax = fig.add_axes([0.085, 0.335, 0.645, 0.42])
ax.axvspan(2, 5, color="#f7f8fa", zorder=0)
for name, c in PATHS:
    ax.plot(range(6), M[name], color=c, lw=3.2, marker="o", ms=7, zorder=3, solid_capstyle="round")
for (name, c), ly in zip(PATHS, LABY):
    v = M[name]
    ax.text(5.14, ly + 0.07, f"{name} · {ODDS[name]}%", color=c, fontsize=13, fontweight="bold", family=SANS, va="bottom", clip_on=False)
    ax.text(5.14, ly + 0.03, f"2028 ${fmt(v[3])}T · 2030 ${fmt(v[5])}T", color=MUTE, fontsize=10.5, family=SANS, va="top", clip_on=False)
ax.set_xlim(0, 5)
ax.set_ylim(0, 3.0)
ax.set_xticks(range(6), YRS)
ax.set_yticks([0, 1, 2, 3], ["$0T", "$1T", "$2T", "$3T"])
ax.tick_params(length=0, labelsize=11, colors=MUTE, pad=8)
ax.grid(axis="y", color=GRID, lw=1)
ax.set_axisbelow(True)
for s in ax.spines.values():
    s.set_visible(False)
paused = round(ENG["facts"]["p_2028_paused"] * 100)
p28 = round(ENG["facts"]["binding_constraint_share"]["2028"]["power"] * 100)
footer(fig, y, 5.95,
       f"{paused}% of paths grow 10% or less in 2028 (power is the limit in {p28}%). {P25}% reach $2.5T+. Median 2030: ~${MED30:.1f}T.",
       6.55,
       "Note: Each year hyperscaler capex = the smallest of what demand wants, what cash flow plus bonds can fund and what power can energize\n"
       "(Morgan Stanley capacity adds: -4% in 2028, +38% in 2029); 70% of blocked spend waits a year, a demand shock (10% a year) cancels it.\n"
       "Neoclouds break on credit; outside money lands at its own odds. Scenarios by shape: Bust = 2030 under $1.04T or 2028 down 15%+;\n"
       "Digestion = 2030 within 15% of 2027; Pause, then reload = 2028 growth of 10% or less, then 2030 at least 35% above 2028;\n"
       "Arms race = 25%+ a year; Grind higher = the rest. Outside money includes growth at xAI, Tesla, Apple and companies' own AI servers.",
       ("Source: Morgan Stanley; company filings; announced state programs; Ren actor engine (200,000 paths)", 1 - 7.88 / 8.25))
fig.savefig(os.path.join(OUT, "20261129_ren_exhibit6_v5.png"), facecolor="white")
print("saved both; bridge total", tot, "outside", outside, "odds", ODDS)
