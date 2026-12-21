import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sharpe = pd.read_csv("sharpe_by_regime.csv", index_col=0)
counts = pd.read_csv("counts_by_regime.csv", index_col=0)
current = pd.read_csv("clusters.csv", index_col=0)["regime"].iloc[-1]   # latest regime

MIN_MONTHS = 20   # cells with fewer months than this are greyed out

# Order the rows from benign to stressed, with the baseline at the bottom
ORDER = [
    "Normal", "Late-cycle expansion", "Reflation", "Disinflation", "Market wobble",
    "Tightening financial conditions", "Inflationary tightening", "Stagflation",
    "Inflationary recession", "Crisis", "Unconditional",
]
sharpe = sharpe.loc[ORDER]
counts = counts.loc[ORDER]
fig, ax = plt.subplots(figsize=(13, 8))
cmap = plt.get_cmap("RdYlGn").copy()
cmap.set_bad("#e0e0e0")
im = ax.imshow(sharpe.values, cmap=cmap, vmin=-2, vmax=2, aspect="auto")

for i in range(sharpe.shape[0]):
    for j in range(sharpe.shape[1]):
        v, n = sharpe.iloc[i, j], int(counts.iloc[i, j])
        if pd.isna(v):
            label = "n/a"
        else:
            label = f"{v:.2f}\n(n={n})"
            if n < MIN_MONTHS:   # low confidence: fade and hatch the cell
                ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor="white",
                                    alpha=0.6, hatch="///", edgecolor="grey", linewidth=0))
        ax.text(j, i, label, ha="center", va="center", fontsize=8)

# Labels: assets across the top, regimes down the side, current regime flagged
ax.set_xticks(range(sharpe.shape[1]))
ax.set_xticklabels(sharpe.columns, rotation=30, ha="right")
ylabels = [f"▶ {r} (now)" if r == current else r for r in sharpe.index]
ax.set_yticks(range(sharpe.shape[0]))
ax.set_yticklabels(ylabels)

ax.axhline(len(ORDER) - 1.5, color="black", linewidth=1)   # line above the baseline row
fig.colorbar(im, ax=ax, label="Sharpe ratio (excess return / volatility)")
ax.set_title(f"Asset Sharpe ratios by macro regime\n"
            f"(returns 2 months after each reading; hatched = fewer than {MIN_MONTHS} months of data)")
plt.tight_layout()
plt.savefig("sharpe_heatmap.png", dpi=150)
plt.show()

