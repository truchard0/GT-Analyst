"""Ren Exhibit 5 v6: bull-case bridge (left) + every outside leg with its full size, odds and bull-case average (right).
    python exhibit5_legs.py <out_png> <engine_json> <parts_json>"""
import json
import sys

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

OUT, ENG, PARTS = sys.argv[1], json.load(open(sys.argv[2])), json.load(open(sys.argv[3]))
SANS, SERIF = "DejaVu Sans", "DejaVu Serif"
INK, MUTE = "#000000", "#6b6f76"
BLUE, NAVY, GREY, GHOST = "#2554e6", "#071c2c", "#c4c8ce", "#e3e6ea"
BOX = "#edf1fc"
A = PARTS["Arms race"]
ODDS = round(ENG["odds"]["Arms race"] * 100)
P25 = round(ENG["facts"]["p_2030_ge_2500"] * 100)
CASH30 = round(ENG["facts"]["binding_constraint_share"]["2030"]["cash"] * 100)
inp = ENG["inputs"]
# (label, full size $B, odds, parts key)
LEGS = [("US", *inp["state"]["US"], "State US"), ("Gulf", *inp["state"]["Gulf"], "State Gulf"),
        ("Europe", *inp["state"]["Europe"], "State Europe"), ("Asia ex-China", *inp["state"]["Asia ex-China"], "State Asia ex-China"),
        ("Self-built power", *inp["self_power"], "Self-built power"), ("Fleet refresh", *inp["refresh"], "Fleet refresh"),
        ("Physical AI", *inp["physical"], "Physical AI"), ("Agentic AI", *inp["agentic"], "Agentic AI"),
        ("Orbital", *inp["orbital"], "Orbital"), ("Self-builders", *inp["self_build"], "Self-builders"),
        ("Enterprise", *inp["enterprise"], "Enterprise")]
outside = sum(round(A[k]) for *_, k in LEGS)
full = sum(s for _, s, _, _ in LEGS)
hs, neo = round(A["Hyperscalers"]) - 800, round(A["Neoclouds"]) - 146
tot = 946 + hs + neo + outside

W, H = 11.0, 9.3
fig = plt.figure(figsize=(W, H), dpi=200)
fig.patch.set_facecolor("white")
y = lambda inch: 1 - inch / H  # noqa: E731
fig.text(0.04, y(0.42), "Exhibit 5", fontsize=11, fontweight="bold", family=SANS, color=INK)
fig.text(0.04, y(0.55), f"In the bull case, the hyperscalers do most of the work. Eleven\noutside legs add about ${outside}B on average, of ${full}B if all landed",
         fontsize=21, family=SERIF, color=INK, va="top", linespacing=1.15)
fig.text(0.04, y(1.6), f"Arms race (engine odds {ODDS}%): average 2030 build-up across its paths, $B", fontsize=12.5, family=SANS, color=MUTE)

# ---- left: bridge ----
ax = fig.add_axes([0.05, y(6.35), 0.36, y(2.25) - y(6.35)])
STEPS = [("2026", "Morgan Stanley", 946, "base"), ("Hyper-\nscalers", "Own growth", hs, "add"),
         ("Neo-\nclouds", "Credit-led", neo, "add"), ("Outside\nmoney", "11 legs, right", outside, "add"), ("2030", "Arms race", tot, "total")]
run = 0
for i, (nm, sub, v, kind) in enumerate(STEPS):
    if kind == "base":
        ax.bar(i, v, 0.64, color=GREY); top, lab, run = v, f"${v:,}B", v
    elif kind == "total":
        ax.bar(i, v, 0.64, color=NAVY); top, lab = v, f"${v:,}B"
    else:
        ax.bar(i, v, 0.64, bottom=run, color=BLUE); top, lab = run + v, f"+${v:,}B"; run += v
    if i < len(STEPS) - 1:
        ax.plot([i + 0.32, i + 0.68], [run, run], color="#9aa0a8", lw=1)
    ax.text(i, top + 30, lab, ha="center", va="bottom", fontsize=10.5, fontweight="bold", family=SANS, color=INK)
    ax.text(i, -0.03, nm, ha="center", va="top", fontsize=9.2, fontweight="bold", family=SANS, color=INK, transform=ax.get_xaxis_transform(), linespacing=1.05)
    pass  # ax.text(i, -0.135, sub, ha="center", va="top", fontsize=7.8, family=SANS, color=MUTE, transform=ax.get_xaxis_transform())
ax.set_xlim(-0.55, len(STEPS) - 0.45)
ax.set_ylim(0, 2900)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#9aa0a8")
ax.set_xticks([]); ax.set_yticks([])

# ---- right: the eleven legs ----
bx = fig.add_axes([0.47, y(6.6), 0.49, y(2.15) - y(6.6)])
bx.axis("off")
n = len(LEGS)
bx.set_xlim(0, 1); bx.set_ylim(n + 0.2, -1.45)
X0, XW = 0.27, 0.40            # bar area; scaled so $200B = XW
sc = XW / 200
bx.text(0, -1.0, "Outside leg", fontsize=9.2, fontweight="bold", family=SANS, color=INK, va="center")
bx.text(1.0, -1.0, "Size if it lands · odds → bull-case avg", fontsize=9.2, fontweight="bold", family=SANS, color=INK, va="center", ha="right")
bx.plot([0, 1], [-0.62, -0.62], color=INK, lw=1)
for j, (nm, size, p, key) in enumerate(LEGS):
    yy = j + 0.1
    if j == 0:
        bx.text(0, yy - 0.4, "State money", fontsize=7.6, family=SANS, color=MUTE, va="center")
    pad = "   " if j < 4 else ""
    bx.text(0, yy + 0.08, pad + nm, fontsize=9.4, family=SANS, color=INK, va="center")
    bx.barh(yy + 0.08, size * sc, 0.56, left=X0, color=GHOST)
    bx.barh(yy + 0.08, A[key] * sc, 0.56, left=X0, color=BLUE)
    plus = "+" if key in ("Self-builders", "Enterprise") else ""
    bx.text(1.0, yy + 0.08, f"{plus}${size:.0f}B · {p:.0%} → ${A[key]:.0f}B", fontsize=9.2, family=SANS, color=INK, va="center", ha="right")
    if j == 3:
        bx.plot([0, 1], [yy + 0.58, yy + 0.58], color="#d9dce0", lw=0.8)
bx.plot([0, 1], [n + 0.0, n + 0.0], color=INK, lw=1)
bx.text(0, n + 0.12, "Total", fontsize=9.4, fontweight="bold", family=SANS, color=INK, va="top")
bx.text(1.0, n + 0.12, f"${full}B if all land → ${outside}B", fontsize=9.4, fontweight="bold", family=SANS, color=INK, va="top", ha="right")

# ---- footer ----
fa = fig.add_axes([0, 0, 1, 1], zorder=-1)
fa.axis("off"); fa.set_xlim(0, 1); fa.set_ylim(0, 1)
b0 = y(7.6)
fa.add_patch(FancyBboxPatch((0.058, b0), 0.884, y(6.95) - b0, boxstyle="round,pad=0,rounding_size=0.004", fc=BOX, ec="none"))
fig.text(0.072, (b0 + y(6.95)) / 2, f"Odds of $2.5T or more by 2030: {P25}%. The big five's cash flow has grown ~20% a year since 2015, so cash\nis rarely the limit ({CASH30}% of paths in 2030). Demand and power set the ceiling.",
         fontsize=10.2, family=SANS, color="#333a44", va="center")
fig.text(0.04, y(7.85),
         "Note: Grey = the leg's full yearly size by 2030 if it lands; blue = its average across the engine's Arms race paths (no 2028 pause, 25%+ a year).\n"
         "Legs land a bit more often there than their stated odds, because those paths have no demand shock. A shock stops refresh and self-builders\n"
         "and halves enterprise; a Hormuz flare delays the Gulf a year. Self-builders (xAI, Tesla, Apple) and enterprise (companies' own AI servers)\n"
         "count only growth above their 2026 level. China is left out.",
         fontsize=9.2, family=SANS, color=MUTE, va="top", linespacing=1.5)
fig.text(0.04, y(8.95), "Source: Morgan Stanley; company filings (cash flow 2015 to Q3 2026); state programs; Ren actor engine (200,000 paths)",
         fontsize=9.2, family=SANS, color=MUTE, va="top")
fig.text(0.96, y(8.92), "Ren ⚡", fontsize=14, family=[SERIF, "Segoe UI Emoji", "Segoe UI Symbol"], color=INK, ha="right", va="top")
fig.savefig(OUT, facecolor="white")
print("saved", OUT, "outside", outside, "full", full, "total", tot)
