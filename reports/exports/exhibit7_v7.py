"""Redo of Ren's Exhibit 7 (scenario table) with corrected levels and engine odds, in the paper's own exhibit style.
    python exhibit7.py <out.png>"""
import sys
import textwrap

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False
import matplotlib.pyplot as plt  # noqa: E402

OUT = sys.argv[1]
ROWS = [
    ("Arms race · $2.59T · 19%",
     "No 2028 pause: demand stays strong, new power arrives on time and hyperscalers keep growing ~25% a year (~$1.8T of their own capex)",
     "2027 guides far above the $1.1T hyperscaler consensus; capex past 100% of operating cash flow, funded by bonds and leases",
     "Compute, power equipment, optics, anything supply-short"),
    ("Pause, then reload · $2.38T · 32%",
     "Power capacity shrinks in 2028 (Morgan Stanley: -4%), spending holds near $1.3T, then 2029's +38% grid adds release the waiting backlog",
     "Interconnection and turbine delays in 2027 guidance; chips ordered for sites not yet powered; 2029 capacity on schedule",
     "Power equipment and grid first, then compute and networking in 2029"),
    ("Grind higher · $1.97T · 23%",
     "Demand fades: growth slows each year and stays under the cash and power ceilings, but dollars keep rising",
     "2027 guides land near the $1.1T hyperscaler consensus; GPU rents flat; 2028 guides +10-15%",
     "Diversified platforms; quality over beta"),
    ("Digestion · $1.26T · 9%",
     "Spending stalls at the 2027 level: demand stops growing and boards turn back to buybacks (capex is already 94% of operating cash flow)",
     "Buybacks resume; capex guides flat; DRAM and NAND contract prices fall",
     "Cash-rich platforms; software that uses cheaper compute"),
    ("Bust · $0.86T · 17%",
     "A lab can't meet its commitments, credit tightens, or an efficiency shock leaves capacity idle; the backlog is cancelled, not deferred",
     "GPU rents roll over; AI bond spreads widen; lab commitments renegotiated",
     "Buyers of compute; hurts new-build suppliers"),
]
HDR = ("Scenario · 2030 · engine odds", "What has to be true", "Signal to watch in 2027", "Favors")
X = [0.03, 0.235, 0.53, 0.79]
WRAP = [33, 54, 46, 34]
W, H = 17.0, 7.4
fig = plt.figure(figsize=(W, H), dpi=110)
fig.patch.set_facecolor("white")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")
INK, MUTE, LINE = "#111111", "#6b6f76", "#c9ccd1"
ax.text(0.03, 0.955, "Exhibit 7", fontsize=11, fontweight="bold", color=INK, family="Arial")
ax.text(0.03, 0.915, "Each scenario needs something specific to go right or wrong. The likeliest turns\non power in 2028, not on demand. Each has a signal you can watch in 2027",
        fontsize=21, color=INK, family="Georgia", va="top", linespacing=1.25)
ax.text(0.03, 0.788, "What has to be true, the early signal, who it favors, and the odds from the actor engine (200,000 simulated paths)", fontsize=11.5, color=MUTE, family="Arial")
y = 0.755
for x, h in zip(X, HDR):
    ax.text(x, y, h, fontsize=10.5, fontweight="bold", color=INK, family="Arial", va="top")
y -= 0.035
ax.plot([0.03, 0.97], [y, y], color=INK, lw=1.2)
LH = 0.026
for r in ROWS:
    cells = [textwrap.wrap(c, w) for c, w in zip(r, WRAP)]
    n = max(len(c) for c in cells)
    y -= 0.018
    for j, (x, c) in enumerate(zip(X, cells)):
        ax.text(x, y, "\n".join(c), fontsize=10.5, color=INK, family="Arial", va="top", linespacing=1.35,
                fontweight="bold" if j == 0 else "normal")
    y -= n * LH + 0.014
    ax.plot([0.03, 0.97], [y, y], color=LINE, lw=0.8)
ax.text(0.03, y - 0.03, "Note: Dollar levels are each scenario's median 2030 AI capex: hyperscalers plus neoclouds (about $946B in 2026) plus outside money, incl. growth at xAI, Tesla, Apple and company-owned AI servers.\n"
        "Odds: actor engine (demand, cash and power limits; outside money at its own odds); median 2030 about $2.1T, 23% of paths reach $2.5T or more. Cash flow grows ~20% a year, as in 2015-25. China is left out.",
        fontsize=8.6, color=MUTE, family="Arial", va="top", linespacing=1.5)
ax.text(0.03, y - 0.083, "Source: Ren scenarios; Morgan Stanley; company filings (cash flow 2015 to Q3 2026); announced state programs; Ren actor engine", fontsize=8.6, color=MUTE, family="Arial", va="top")
ax.text(0.97, y - 0.075, "Ren ⚡", fontsize=12, color=INK, family="Segoe UI Symbol", ha="right", va="top")
fig.savefig(OUT, facecolor="white")
print("saved", OUT, "bottom y", round(y, 3))
