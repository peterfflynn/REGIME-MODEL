import pandas as pd
import matplotlib.pyplot as plt

# Load the saved data (no re-downloading)
macro = pd.read_csv("macro.csv", index_col=0, parse_dates=True)
rec = pd.read_csv("recession.csv", index_col=0, parse_dates=True).squeeze()
rec = rec.loc[macro.index[0]:]   # match the macro data's start date

# Readable titles for each panel
TITLES = {
    "Inflation": "Inflation (CPI, YoY %)",
    "Growth": "Growth (CFNAI, 3m avg)",
    "Fin_Cond": "Financial conditions (NFCI, + = tighter)",
    "vol": "Risk appetite (S&P 500 realised vol, %)",
    "Inflation_chg": "Change in inflation (3m)",
    "Growth_chg": "Change in growth (3m)",
    "Fin_Cond_chg": "Change in financial conditions (3m)",
}

plt.style.use("seaborn-v0_8-whitegrid")
fig, axes = plt.subplots(4, 2, figsize=(14, 10), sharex=True)
axes = axes.flatten()

for ax, (col, title) in zip(axes, TITLES.items()):
    ax.plot(macro.index, macro[col], linewidth=1.2, color="#1f4e79")
    if col != "vol":
        ax.axhline(0, color="grey", linewidth=0.8)        # zero line
    ax.fill_between(rec.index, 0, 1, where=rec.values == 1,
                    transform=ax.get_xaxis_transform(),
                    color="grey", alpha=0.2)               # shade recessions
    ax.set_title(title, fontsize=11, loc="left")

axes[-1].axis("off")                       # 7 charts in an 8-slot grid
axes[5].tick_params(labelbottom=True)      # show dates under the right-hand column too
fig.suptitle("US macro regime variables, 1971–2026 (shaded = recessions)", fontsize=14)
fig.tight_layout()
fig.savefig("macro_variables.png", dpi=150)
plt.show()

