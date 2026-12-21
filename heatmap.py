import pandas as pd
import matplotlib.pyplot as plt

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
masked = sharpe.where(counts >= MIN_MONTHS)   # keep only cells with enough data

fig, ax = plt.subplots(figsize=(12, 7))
cmap = plt.get_cmap("RdYlGn").copy()
cmap.set_bad("#e0e0e0")                          # grey for blanked-out cells
im = ax.imshow(masked.values, cmap=cmap, vmin=-2, vmax=2, aspect="auto")

# Write the number in each cell
for i in range(masked.shape[0]):
    for j in range(masked.shape[1]):
        v = masked.iloc[i, j]
        ax.text(j, i, "n/a" if pd.isna(v) else f"{v:.2f}",
                ha="center", va="center", fontsize=9)

# Labels: assets across the top, regimes down the side, current regime flagged
ax.set_xticks(range(masked.shape[1]))
ax.set_xticklabels(masked.columns, rotation=30, ha="right")
ylabels = [f"▶ {r} (now)" if r == current else r for r in masked.index]
ax.set_yticks(range(masked.shape[0]))
ax.set_yticklabels(ylabels)

ax.axhline(len(ORDER) - 1.5, color="black", linewidth=1)   # line above the baseline row
fig.colorbar(im, ax=ax, label="Sharpe ratio (excess return / volatility)")
ax.set_title(f"Asset Sharpe ratios by macro regime\n"
            f"(returns 2 months after each reading; grey = fewer than {MIN_MONTHS} months of data)")
plt.tight_layout()
plt.savefig("sharpe_heatmap.png", dpi=150)
plt.show()