import pandas as pd
from sklearn.cluster import KMeans

macro = pd.read_csv("macro.csv", index_col=0, parse_dates=True)

# 1. Standardise: every variable in "standard deviations from average" units
z = (macro - macro.mean()) / macro.std()
z = z.clip(-4, 4)   # cap extreme outliers (e.g. COVID)

# 2. Cluster the months into 10 groups
kmeans = KMeans(n_clusters=10, n_init=50, random_state=42)
z["cluster"] = kmeans.fit_predict(z)

# 3. The fingerprint: median z-score of each variable within each cluster
profile = z.groupby("cluster").median().round(2)
profile["months"] = z["cluster"].value_counts().sort_index()
print(profile.sort_values("months", ascending=False))

z.to_csv("clusters.csv")   # save for charts and asset analysis later

import matplotlib.pyplot as plt

# 1. Give each cluster a name (provisional until we check the dates)
NAMES = {
    6: "Normal",
    0: "Disinflation",
    1: "Late-cycle expansion",
    7: "Market wobble",
    8: "Reflation",
    4: "Inflationary tightening",
    3: "Tightening financial conditions",
    5: "Inflationary recession",
    2: "Stagflation",
    9: "Crisis",
}

import os
import numpy as np
from scipy.optimize import linear_sum_assignment

REF_FILE = "reference_profiles.csv"
features = profile.drop(columns="months")

if os.path.exists(REF_FILE):
    # Later runs: match each new cluster to the closest saved fingerprint
    ref = pd.read_csv(REF_FILE, index_col=0)
    dist = np.linalg.norm(features.values[:, None, :] - ref.values[None, :, :], axis=2)
    rows, cols = linear_sum_assignment(dist)
    names = {features.index[r]: ref.index[c] for r, c in zip(rows, cols)}
else:
    # First run: save today's named fingerprints as the reference
    names = NAMES
    features.rename(index=NAMES).to_csv(REF_FILE)

z["regime"] = z["cluster"].map(names)

# 2. Which years each regime appears in (to check the names make sense)
for c in profile.sort_values("months", ascending=False).index:
    years = sorted(set(z.index[z["cluster"] == c].year))
    print(f"{NAMES[c]:<25} {years}")

# 3. Where are we now?
print("\nLatest month:", z.index[-1].strftime("%b %Y"), "->", z["regime"].iloc[-1])
print(z["regime"].tail(12))

# 4. Timeline chart: one dot per month, coloured by regime
regimes = list(NAMES.values())
codes = z["regime"].map({r: i for i, r in enumerate(regimes)})

fig, ax = plt.subplots(figsize=(14, 4))
ax.scatter(z.index, codes, c=codes, cmap="tab10", s=12)
ax.set_yticks(range(len(regimes)))
ax.set_yticklabels(regimes)
ax.set_title("Macro regime by month, 1971–2026")
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig("regime_timeline.png", dpi=150)
plt.show()

z.to_csv("clusters.csv")

