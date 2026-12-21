import itertools
import pandas as pd
import numpy as np

macro = pd.read_csv("macro.csv", index_col=0, parse_dates=True)
fwd3 = pd.read_csv("fwd3.csv", index_col=0, parse_dates=True)
z = ((macro - macro.mean()) / macro.std()).clip(-4, 4)


def run_analogues(gap, max_episodes, exclude):
    """Run the analogue model with given settings and return a one-line summary."""
    today = z.iloc[-1]
    history = z.iloc[:-exclude]
    dist = np.sqrt(((history - today) ** 2).sum(axis=1))

    # pick the closest months, at most one per episode
    picks = []
    for date in dist.sort_values().index:
        if all(abs((date - p).days) > gap * 30 for p in picks):
            picks.append(date)
        if len(picks) == max_episodes:
            break

    nearest = dist.loc[picks]
    weights = (1 / nearest) / (1 / nearest).sum()
    rets = fwd3.reindex(picks)

    result = {"gap": gap, "episodes": max_episodes, "exclude": exclude}
    for asset in ["Equities", "Oil", "Treasuries"]:
        r = rets[asset].dropna()
        w = weights[r.index]
        result[f"{asset} avg %"] = round(np.average(r, weights=w) * 100, 1)
        result[f"{asset} +ve"] = f"{(r > 0).sum()}/{len(r)}"
    result["years"] = sorted({d.year for d in picks})
    return result


# Try every combination of settings
settings = itertools.product([12, 24], [6, 8, 10], [12, 24])   # gap, episodes, exclusion
rows = [run_analogues(g, m, e) for g, m, e in settings]

table = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(table.to_string(index=False))