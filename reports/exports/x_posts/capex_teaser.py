"""10-second X teaser for the AI capex paper, house style (navy / ivory / mint / coral / brass, Constantia + Bahnschrift).
    python capex_teaser.py <engine_json> <out_mp4> [--still t]"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.animation import FFMpegWriter  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

ENG = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
HANDLE = "@alostquant"
INK, NAVY, DEEP = "#05080d", "#0a1322", "#14294a"
TX, MU, DIM = "#f3eee1", "#9aa6ba", "#5f6c84"
IVORY, MINT, CORAL, BRASS = "#f6efdc", "#7fd6ac", "#f08a72", "#e0b660"
SANS, SERIF = "DejaVu Sans", "DejaVu Serif"
wf = r"C:\Windows\Fonts"
if os.path.exists(os.path.join(wf, "bahnschrift.ttf")):
    for f in ("bahnschrift.ttf", "constan.ttf", "constanb.ttf"):
        fm.fontManager.addfont(os.path.join(wf, f))
    SANS, SERIF = "Bahnschrift", "Constantia"
plt.rcParams.update({"font.family": SANS, "text.color": TX, "axes.unicode_minus": False})

FPS, DUR = 30, 10.0
W, H, DPI = 12.8, 7.2, 150                     # 1920 x 1080
raw = {k: v * 100 for k, v in ENG["odds"].items()}
ODDS = {k: int(v) for k, v in raw.items()}
for k in sorted(raw, key=lambda k: raw[k] - int(raw[k]), reverse=True)[:100 - sum(ODDS.values())]:
    ODDS[k] += 1
M = {k: [0.47, 0.946] + [x / 1000 for x in v] for k, v in ENG["scenario_median_paths"].items()}
F = ENG["facts"]
PAUSE = round(F["p_2028_paused"] * 100)
P2830 = round(F["p_2030_above_2028"] * 100)
TOP27 = round(F["p_top_by_2027"] * 100)
POW28 = round(F["binding_constraint_share"]["2028"]["power"] * 100)
PATHS = [("Arms race", MINT, 2.80), ("Pause, then reload", BRASS, 2.36), ("Grind higher", IVORY, 1.93),
         ("Digestion", MU, 1.36), ("Bust", CORAL, 0.86)]
STATS = [(f"{PAUSE}%", BRASS, "of paths grow 10% or less in 2028", f"power is the limit in {POW28}% of them"),
         (f"{P2830}%", MINT, "spend more in 2030 than in 2028", "the pause reloads in 2029"),
         (f"{TOP27}%", CORAL, "have the dollar top in by 2027", "the bust case is real, not likely")]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def win(t, a, b):
    return ease((t - a) / (b - a))


fig = plt.figure(figsize=(W, H), dpi=DPI, facecolor=INK)
gx, gy = np.meshgrid(np.linspace(0, 1, 200), np.linspace(0, 1, 120))
GRAD = np.clip(0.75 * gx + 0.55 * (1 - gy) - 0.25, 0, 1)
CMAP = LinearSegmentedColormap.from_list("g", [INK, NAVY, DEEP])


def draw(t):
    fig.clf()
    bg = fig.add_axes([0, 0, 1, 1]); bg.axis("off")
    bg.imshow(GRAD, extent=[0, 1, 0, 1], aspect="auto", origin="lower", cmap=CMAP, zorder=0)
    bg.set_xlim(0, 1); bg.set_ylim(0, 1)
    # handle mark (always on)
    bg.scatter([0.93], [0.905], s=1700, facecolors="none", edgecolors=BRASS, linewidths=1.6, zorder=3)
    bg.scatter([0.93], [0.905], marker="D", s=52, color=BRASS, zorder=4)
    fig.text(0.93, 0.835, HANDLE, color=BRASS, fontsize=13, ha="center", va="center")
    # header
    a = win(t, 0.0, 0.7)
    fig.text(0.05, 0.94, " ".join("ALOSTQUANT") + "   ·   " + " ".join("RESEARCH PREVIEW"), color=BRASS, fontsize=10, va="center", alpha=a)
    fig.text(0.05, 0.865, "Is 2028 the AI capex top?", color=TX, fontsize=38, fontfamily=SERIF, fontweight="bold", va="center",
             alpha=win(t, 0.15, 0.9))
    fig.text(0.05, 0.79, "200,000 simulated paths. Every year, spending is the smallest of what demand wants,\nwhat cash flow plus bonds can fund, and what power can energize.",
             color=MU, fontsize=13, va="center", linespacing=1.4, alpha=win(t, 0.5, 1.3))
    # chart
    ca = win(t, 1.6, 2.2)
    if ca > 0:
        ax = fig.add_axes([0.065, 0.185, 0.50, 0.50], facecolor="none")
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_xlim(0, 5); ax.set_ylim(0, 3.0)
        ax.axvspan(2, 5, color=DEEP, alpha=0.45 * ca, zorder=0, lw=0)
        for yv in (1, 2, 3):
            ax.axhline(yv, color=DIM, lw=0.7, alpha=0.6 * ca, zorder=1)
        ax.set_xticks(range(6), ["2025", "2026", "2027E", "2028E", "2029E", "2030E"])
        ax.set_yticks([0, 1, 2, 3], ["$0T", "$1T", "$2T", "$3T"])
        ax.tick_params(length=0, labelsize=11, colors=MU, pad=8)
        for lab in ax.get_xticklabels() + ax.get_yticklabels():
            lab.set_alpha(ca)
        p = win(t, 2.1, 5.4) * 5.0                      # x reached by the drawing pen
        xs = np.linspace(0, 5, 251)
        for nm, c, ly in PATHS:
            ys = np.interp(xs, range(6), M[nm])
            keep = xs <= p + 1e-9
            lw = 4.2 if nm == "Pause, then reload" else 3.0
            ax.plot(xs[keep], ys[keep], color=c, lw=lw, solid_capstyle="round", zorder=3, alpha=ca)
            if keep.any():
                ax.scatter([xs[keep][-1]], [ys[keep][-1]], s=40 if p < 5 else 55, color=c, zorder=4, alpha=ca)
            la = win(t, 5.2, 5.9)
            if la > 0:
                ax.text(5.13, ly + 0.06, f"{nm} · {ODDS[nm]}%", color=c, fontsize=14, fontweight="bold", va="bottom",
                        clip_on=False, alpha=la)
                ax.text(5.13, ly + 0.02, f"2030 ${M[nm][5]:.1f}T", color=MU, fontsize=11, va="top", clip_on=False, alpha=la)
    # stats column
    for i, (big, c, l1, l2) in enumerate(STATS):
        sa = win(t, 6.0 + 0.85 * i, 6.6 + 0.85 * i)
        if sa <= 0:
            continue
        y = 0.62 - 0.175 * i
        dx = 0.02 * (1 - sa)
        fig.text(0.775 + dx, y, big, color=c, fontsize=46, fontfamily=SERIF, fontweight="bold", va="center", alpha=sa)
        fig.text(0.775 + dx, y - 0.062, l1, color=TX, fontsize=13, va="center", alpha=sa)
        fig.text(0.775 + dx, y - 0.098, l2, color=MU, fontsize=11, va="center", alpha=sa)
    # close
    za = win(t, 8.8, 9.4)
    if za > 0:
        fig.text(0.05, 0.065, "2028 looks like a pause, not the top.", color=BRASS, fontsize=24, fontfamily=SERIF, fontweight="bold",
                 va="center", alpha=za)
        fig.text(0.96, 0.065, "Full breakdown on Substack soon", color=TX, fontsize=13, ha="right", va="center", alpha=za)
    else:
        fig.text(0.05, 0.065, "Median path of each scenario. Hyperscalers, neoclouds and outside money, $T. Not investment advice.",
                 color=DIM, fontsize=10, va="center", alpha=win(t, 2.0, 2.6))
    fig.add_artist(plt.Line2D([0.04, 0.96], [0.105, 0.105], color=DIM, lw=0.8, alpha=win(t, 0.3, 1.0)))


if "--still" in sys.argv:
    tt = float(sys.argv[sys.argv.index("--still") + 1])
    draw(tt)
    fig.savefig(OUT, facecolor=INK)
    print("still", OUT, tt)
    sys.exit(0)
plt.rcParams["animation.ffmpeg_path"] = "ffmpeg"
wr = FFMpegWriter(fps=FPS, codec="libx264", bitrate=6000, extra_args=["-pix_fmt", "yuv420p", "-movflags", "+faststart"])
with wr.saving(fig, OUT, DPI):
    for k in range(int(FPS * DUR)):
        draw(k / FPS)
        wr.grab_frame(facecolor=INK)
print("saved", OUT, ODDS, PAUSE, P2830, TOP27, POW28)
