"""Ren Exhibit 9 (stress test) redrawn in its original style; rows 2-4 updated to the actor engine.
    python exhibit9_v2.py <out_png>"""
import sys
import textwrap

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False
import matplotlib.pyplot as plt  # noqa: E402

SANS, SERIF = "DejaVu Sans", "DejaVu Serif"
INK, MUTE, BLUE, RED, LINE = "#000000", "#6b6f76", "#2554e6", "#a51c1c", "#d9dce0"
ROWS = [
    ("Consensus always underestimates capex", "Holds, with a caveat", BLUE,
     "True for 2024-26, but past revisions are not a law. The 2028 cuts come from supply-chain models, not just bears"),
    ("Capex above 90% of cash flow caps 2028", "Weak", RED,
     "Cash flow has grown ~20% a year since 2015 and bonds fill gaps. In the simulation power, not cash, caps 2028 in ~3 of 4 paths"),
    ("Fleet refresh adds ~$200B by 2030", "Weak", RED,
     "Hyperscalers depreciate servers over ~6 years, and rising H100 rents mean old chips keep earning. I give it 50% odds: ~$120B on average in the bull path"),
    ("State money adds ~$250B", "Weak", RED,
     "Gartner's 1% of GDP is a need, not money committed. Scored region by region it lands at 25-40% odds: ~$100B on average in the bull path"),
    ("Token growth supports the bull case", "Holds partly", BLUE,
     "Tokens grew ~7x, but most are free. Paid revenue is ~$250B against $1.42T needed"),
    ("A glut is forming in 2028", "Weak today", RED,
     "GPU rents are rising, not falling. A glut would show up in rental prices first, and it hasn't"),
    ("Physical AI and orbital move the needle", "Weak before 2030", RED,
     "Waymo and humanoid volumes are real but small; orbital compute is unproven. They matter after 2030"),
]
W, H = 11.0, 6.85
fig = plt.figure(figsize=(W, H), dpi=200)
fig.patch.set_facecolor("white")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
ax.text(0.44, 0.42, "Exhibit 9", fontsize=11, fontweight="bold", family=SANS, color=INK, va="center")
ax.text(0.44, 0.58, "Stress-testing my own paper: three of the bull drivers are weaker\nthan they look, and the main bear signal points the other way",
        fontsize=19.5, family=SERIF, color=INK, va="top", linespacing=1.2)
ax.text(0.44, 1.55, "Each key claim, whether it holds up, and what weakens it", fontsize=11, family=SANS, color=MUTE, va="center")
X = [0.48, 3.54, 5.11]
for x, h in zip(X, ("Claim", "Verdict", "What weakens it")):
    ax.text(x, 1.9, h, fontsize=9, fontweight="bold", family=SANS, color=MUTE, va="center")
ax.plot([0.44, 10.54], [2.04, 2.04], color=INK, lw=1.2)
y = 2.04
for claim, verdict, col, why in ROWS:
    lines = textwrap.wrap(why, 80)
    h = 0.34 + 0.14 * len(lines)
    ty = y + 0.18
    ax.text(X[0], ty, claim, fontsize=9.2, fontweight="bold", family=SANS, color=INK, va="top")
    ax.text(X[1], ty, verdict, fontsize=9.2, fontweight="bold", family=SANS, color=col, va="top")
    ax.text(X[2], ty, "\n".join(lines), fontsize=9.2, family=SANS, color="#333a44", va="top", linespacing=1.45)
    y += h
    ax.plot([0.44, 10.54], [y, y], color=LINE, lw=0.8)
ax.text(0.44, y + 0.2, "Note: Verdicts are Ren's judgment based on the sources cited in the paper; odds and averages from the Ren actor engine (200,000 paths).",
        fontsize=8.2, family=SANS, color=MUTE, va="center")
ax.text(0.44, y + 0.35, "Source: SiliconANGLE on depreciation schedules; Silicon Data rental index; Gartner; J.P. Morgan; Goldman Sachs; company filings; Ren analysis",
        fontsize=8.2, family=SANS, color=MUTE, va="center")
ax.text(10.54, y + 0.28, "Ren ⚡", fontsize=14, family=[SERIF, "Segoe UI Emoji", "Segoe UI Symbol"], color=INK, ha="right", va="center")
fig.savefig(sys.argv[1], facecolor="white")
print("saved", sys.argv[1], "bottom", round(y + 0.35, 2), "of", H)
