import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

macro = pd.read_csv("macro.csv", index_col=0, parse_dates=True)
fwd3 = pd.read_csv("fwd3.csv", index_col=0, parse_dates=True)

# 1. Same standardisation as the clustering
z = ((macro - macro.mean()) / macro.std()).clip(-4, 4)

# 2. Today's fingerprint vs every past month
today = z.iloc[-1]
history = z.iloc[:-12]          # exclude the last 12 months so today can't match itself
dist = np.sqrt(((history - today) ** 2).sum(axis=1))   # distance across all 7 variables

# 3. Closest months, but at most one per episode (picks must be GAP months apart)
GAP = 12            # minimum months between analogue picks
MAX_EPISODES = 8    # how many separate historical episodes to use

picks = []
for date in dist.sort_values().index:              # go through months from closest to furthest
    if all(abs((date - p).days) > GAP * 30 for p in picks):
        picks.append(date)                         # keep it only if it's far from every pick so far
    if len(picks) == MAX_EPISODES:
        break

nearest = dist.loc[picks]
weights = (1 / nearest) / (1 / nearest).sum()

# 4. What happened next: weighted average of the following quarter's returns
def weighted_avg(col):
    col = col.loc[nearest.index].dropna()
    return np.average(col, weights=weights[col.index]) * 100 if len(col) else np.nan

outlook = pd.DataFrame({
    "Analogue next-quarter %": fwd3.apply(weighted_avg).round(1),
    "All-history average %": (fwd3.mean() * 100).round(1),
})
print("\nNext-quarter excess returns after the closest analogues vs normal:")
print(outlook)

# Show what happened after EACH episode separately
episodes = (fwd3.loc[nearest.index] * 100).round(1)
episodes.insert(0, "weight %", (weights * 100).round(1))
print("\nNext-quarter excess return (%) after each analogue episode:")
print(episodes.to_string())

positive = (fwd3.loc[nearest.index] > 0).sum()
print("\nNumber of episodes where the next quarter was positive (out of",
    len(nearest), "):")
print(positive)

# 5. Chart: which periods look like today (like Figure 15.3)
closeness = pd.Series(0.0, index=z.index)
closeness[weights.index] = weights * 100
fig, ax = plt.subplots(figsize=(14, 4))
ax.bar(closeness.index, closeness.values, width=60, color="#1f4e79")
ax.set_ylabel("Weight (%)")
ax.set_title(f"Which past months look most like {z.index[-1]:%b %Y}?")
plt.tight_layout()
plt.savefig("analogues.png", dpi=150)
plt.show()