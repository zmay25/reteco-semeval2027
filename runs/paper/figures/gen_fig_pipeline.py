"""Figure 1: the three-stage pipeline with dev nDCG@10 after each stage (ACL full width)."""
import os

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "pdf.fonttype": 42, "savefig.dpi": 300})

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 6.8, 1.95
FILL, EDGE, INK, MUTED = "#F7F7F5", "#C8C8C8", "#222222", "#555555"

# x, width, accent, title, body lines, score line
boxes = [
    (0.00, 1.00, "#7B8794", "Query", ["1a: the question", "1b: question + step"], None),
    (1.20, 1.45, "#4A90D9", "Stage 1: BM25 pool", ["official baseline", "BM25, k1 = 0.9, b = 0.4", "keep the top 1,000"],
     "1a .1147   1b .1177"),
    (2.90, 1.40, "#5BA58B", "Stage 2: dense re-rank", ["nomic-embed-text", "cosine similarity", "re-order all 1,000"],
     "1a .2973   1b .3153"),
    (4.55, 2.25, "#D4A252", "Stage 3: time-aware LLM re-rank", ['Qwen3.5-4B, top 15 only',
     '(1) name the time the answer should be about', '      e.g. "1933 to 1945"', "(2) grade each document 0 to 3",
     "      score = expected grade", "(3) RRF of dense rank and grade rank"],
     "1a .3167   1b .3296"),
]

fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

y0, bh = 0.42, 1.48
for x, w, accent, title, lines, score in boxes:
    ax.add_patch(FancyBboxPatch((x, y0), w, bh, boxstyle="round,pad=0,rounding_size=0.04",
                                facecolor=FILL, edgecolor=EDGE, linewidth=0.6))
    ax.add_patch(Rectangle((x, y0), 0.06, bh, facecolor=accent, edgecolor="none"))
    ax.text(x + 0.13, y0 + bh - 0.14, title, fontsize=8.5, fontweight="bold", color=INK, va="top")
    step = 0.17 if len(lines) > 3 else 0.2
    for i, line in enumerate(lines):
        ax.text(x + 0.13, y0 + bh - 0.42 - i * step, line, fontsize=7.5, color=INK, va="top")
    if score:
        ax.text(x + w / 2, y0 - 0.16, score, fontsize=7.5, color=MUTED, ha="center", va="center")

arrows = [(1.00, 1.20, ""), (2.65, 2.90, "1,000"), (4.30, 4.55, "15")]
for xa, xb, label in arrows:
    ax.add_patch(FancyArrowPatch((xa + 0.02, y0 + bh / 2), (xb - 0.02, y0 + bh / 2), arrowstyle="-|>",
                                 mutation_scale=8, linewidth=0.9, color=MUTED))
    if label:
        ax.text((xa + xb) / 2, y0 + bh / 2 + 0.09, label, fontsize=7, color=MUTED, ha="center", va="bottom")

ax.text(0.50, y0 - 0.16, "dev nDCG@10", fontsize=7.5, fontweight="bold", color=MUTED, ha="center", va="center")

fig.savefig(os.path.join(OUT, "fig_pipeline.pdf"))
fig.savefig(os.path.join(OUT, "fig_pipeline.png"), dpi=300)
print("saved", os.path.join(OUT, "fig_pipeline.pdf"))
