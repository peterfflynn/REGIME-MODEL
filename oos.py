import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from scipy.optimize import linear_sum_assignment

macro = pd.read_csv("macro.csv", index_col=0, parse_dates=True)
fwd3 = pd.read_csv("fwd3.csv", index_col=0, parse_dates=True)
ref = pd.read_csv("reference_profiles.csv", index_col=0)        # named fingerprints from the main model
insample = pd.read_csv("clusters.csv", index_col=0, parse_dates=True)["regime"]

START = "1991-01-01"                                # first 20 years used only for training
refit_dates = macro.loc[START:].index[::12]         # rebuild the model once a year

oos = {}
for i, T in enumerate(refit_dates):
    # 1. Train using ONLY data available up to date T
    train = macro.loc[:T]
    mu, sd = train.mean(), train.std()
    z_train = ((train - mu) / sd).clip(-4, 4)

    km = KMeans(n_clusters=10, n_init=20, random_state=42).fit(z_train)
    labels = pd.Series(km.labels_, index=z_train.index)
    prof = z_train.groupby(labels).median()[ref.columns]

    # 2. Name the clusters by matching to the reference fingerprints
    dist = np.linalg.norm(prof.values[:, None, :] - ref.values[None, :, :], axis=2)
    rows, cols = linear_sum_assignment(dist)
    names = {prof.index[r]: ref.index[c] for r, c in zip(rows, cols)}

    # 3. Classify the next 12 months with this model (as if in real time)
    end = refit_dates[i + 1] if i + 1 < len(refit_dates) else pd.Timestamp.max
    block = macro[(macro.index >= T) & (macro.index < end)]
    z_block = ((block - mu) / sd).clip(-4, 4)
    for date, c in zip(block.index, km.predict(z_block)):
        oos[date] = names[c]

oos = pd.Series(oos, name="oos_regime")

# 4. How often does the real-time regime match the full-hindsight regime?
both = pd.concat([oos, insample.rename("insample")], axis=1).dropna()
agree = (both["oos_regime"] == both["insample"]).mean() * 100
print(f"Real-time regime matches hindsight regime {agree:.0f}% of the time since {START[:4]}")
print(f"Real-time regime today ({oos.index[-1]:%b %Y}): {oos.iloc[-1]}\n")

# 5. Do the regime -> return patterns still hold in real time?
assets = ["Equities", "Treasuries", "USD", "EM equities", "Oil"]

def summary(regimes):
    d = fwd3[assets].join(regimes, how="inner")
    g = d.groupby(regimes.name)
    out = (g[assets].mean() * 100).round(1)
    out["months"] = g.size()
    return out.sort_values("months", ascending=False)

print("REAL-TIME (out-of-sample) avg next-quarter excess return %:")
print(summary(oos).to_string())
print("\nHINDSIGHT (in-sample, same period) for comparison:")
print(summary(insample.loc[START:]).to_string())

oos.to_csv("oos_regimes.csv")