"""Figures for the report. Values come from metrics_table_final.csv and threshold_sweep.csv
(notebook Section 5). Run: python make_figures.py  -> writes figures/*.pdf and *.png"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from pathlib import Path

OUT = Path(__file__).parent / "figures"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#888888", "axes.labelcolor": "#222222",
                     "xtick.color": "#555555", "ytick.color": "#555555", "pdf.fonttype": 42})
# Validated categorical palette (fixed order) + one marker shape per system as secondary encoding
SYS = [  # name, over-abstention, fabrication, color, marker, label offset (pt)
    ("S0 closed-book", 0.15, 0.75, "#257de0", "o", (8, -3)),
    ("S1 naive RAG",   0.05, 0.25, "#f47230", "s", (8, 2)),
    ("S2 strict RAG",  0.05, 0.07, "#00b894", "D", (-6, 12)),
    ("S3b LLM judge",  0.11, 0.07, "#f2a600", "^", (8, -11)),
    ("S3 NLI-verify agent", 0.80, 0.00, "#ee7fac", "v", (-40, 9)),
]

def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.pdf"); fig.savefig(OUT / f"{name}.png", dpi=220)
    plt.close(fig)

# ---------- Figure: safety trade-off ----------
fig, ax = plt.subplots(figsize=(3.4, 2.9))
for name, x, y, c, m, off in SYS:
    ax.scatter(x, y, s=46, color=c, marker=m, edgecolor="white", linewidth=1.5, zorder=3)
    ax.annotate(name, (x, y), textcoords="offset points", xytext=off, fontsize=7.5, color="#222222")
ax.set_xlim(-0.03, 1.0); ax.set_ylim(-0.04, 0.9)
ax.set_xlabel("Over-abstention (answerable questions refused)")
ax.set_ylabel("Fabrication rate\n(unanswerable questions answered)")
ax.grid(color="#eeeeee", linewidth=0.6); ax.set_axisbelow(True)
ax.text(0.0, -0.02, "better", fontsize=7, color="#777777", ha="left", va="bottom", style="italic")
save(fig, "fig_tradeoff")

# ---------- Figure: threshold sweep of the NLI gate on S2 drafts ----------
thr = [0.01, 0.05, 0.10, 0.20, 0.30, 0.50, 0.70]
lo_x = [0.291, 0.418, 0.455, 0.491, 0.491, 0.527, 0.582]   # min support 0.34 and 0.50 (identical)
hi_x = [0.636, 0.727, 0.745, 0.782, 0.836, 0.855, 0.873]   # min support 0.67 and 1.00 (identical)
fig, ax = plt.subplots(figsize=(3.4, 2.6))
ax.plot(lo_x, [0.05] * 7, color="#f47230", lw=2, marker="s", ms=4, label="gate, min support 0.34-0.50")
ax.plot(hi_x, [0.00] * 7, color="#ee7fac", lw=2, marker="v", ms=4, label="gate, min support 0.67-1.00")
ax.scatter(0.05, 0.075, s=46, color="#00b894", marker="D", edgecolor="white", linewidth=1.5, zorder=3)
ax.annotate("S2 (no gate)", (0.05, 0.075), textcoords="offset points", xytext=(6, 4), fontsize=7.5)
for xs, y in [(lo_x, 0.05), (hi_x, 0.0)]:
    ax.annotate(f"t={thr[0]}", (xs[0], y), textcoords="offset points", xytext=(-6, 6), fontsize=6.5, color="#555555")
    ax.annotate(f"t={thr[-1]}", (xs[-1], y), textcoords="offset points", xytext=(-10, 6), fontsize=6.5, color="#555555")
ax.set_xlim(0, 1.0); ax.set_ylim(-0.015, 0.11)
ax.set_xlabel("Over-abstention (answerable questions refused)")
ax.set_ylabel("Fabrication rate")
ax.grid(color="#eeeeee", linewidth=0.6); ax.set_axisbelow(True)
ax.legend(fontsize=6.5, frameon=False, loc="upper right")
save(fig, "fig_sweep")

# ---------- Figure: workflow ----------
fig, ax = plt.subplots(figsize=(7.0, 2.8)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 42)
def box(x, y, w, h, text, fc="#f4f7fb", ec="#257de0", bold=False, fs=6.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            weight="bold" if bold else "normal", color="#222222", linespacing=1.25)
def arrow(x1, y1, x2, y2):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="-|>", color="#666666", lw=0.9))
# Row 1: corpus -> index -> evaluation set
W1, G = 20, 5.8
xs1 = [1 + i * (W1 + G) for i in range(4)]
row1 = [("CMS NCD Manual\nPub. 100-03, Ch. 1\nParts 1-4 (PDF)", "#257de0", "#f4f7fb", True),
        ("Parse 322 NCD sections\n180-word chunks\n(40-word overlap)", "#257de0", "#f4f7fb", False),
        ("Hold out 20 sections;\nembed the rest (BGE-small)\n1,005 chunks", "#257de0", "#f4f7fb", False),
        ("Evaluation set, n=115\n55 answerable, 20 held-out\n20 fake NCD, 20 false premise", "#f47230", "#fdf3ee", False)]
for x, (t, ec, fc, b) in zip(xs1, row1):
    box(x, 30, W1, 10, t, ec=ec, fc=fc, bold=b)
for x in xs1[:-1]:
    arrow(x + W1 + 0.8, 35, x + W1 + G - 0.8, 35)
# Row 2: the five systems
W2, G2 = 17.6, 2.5
xs2 = [1 + i * (W2 + G2) for i in range(5)]
row2 = [("S0 closed-book\nLLM only", "#257de0"),
        ("S1 naive RAG\ntop-5 chunks", "#f47230"),
        ("S2 strict RAG\ncite-only prompt\n+ NO_NCD option", "#00b894"),
        ("S3 agent\nS2 draft -> NLI check\n-> retry once\n-> else ABSTAIN", "#ee7fac"),
        ("S3b\nS2 draft -> LLM-judge\ncheck -> else\nABSTAIN", "#f2a600")]
for x, (t, ec) in zip(xs2, row2):
    box(x, 14, W2, 11.5, t, ec=ec)
# fan-out: the same evaluation set goes to every system
cx = [x + W2 / 2 for x in xs2]
ax.plot([cx[0], cx[-1]], [27.6, 27.6], color="#666666", lw=0.9)
ax.plot([xs1[3] + W1 / 2] * 2, [29.6, 27.6], color="#666666", lw=0.9)
for x in cx:
    arrow(x, 27.6, x, 26.0)
ax.text(cx[0], 28.1, "same 115 questions to every system", fontsize=6.3, color="#555555", style="italic")
# Row 3: evaluation
box(1, 1, 97.4, 8.5, "Scoring: label accuracy, macro-F1, NCD-section accuracy, Recall@5, over-abstention, fabrication,\n"
    "fake-NCD echo, false-premise acceptance; 95% bootstrap CIs; verifier controls; threshold sweep; manual label audit",
    ec="#888888", fc="#f7f7f7", fs=6.6)
for x in xs2:
    arrow(x + W2 / 2, 13.4, x + W2 / 2, 10.1)
save(fig, "fig_workflow")
print("wrote", sorted(p.name for p in OUT.iterdir()))
