import pandas as pd
from sklearn.cluster import KMeans

macro = pd.read_csv("macro.csv", index_col=0, parse_dates=True)
fwd3 = pd.read_csv("fwd3.csv", index_col=0, parse_dates=True)
z = ((macro - macro.mean()) / macro.std()).clip(-4, 4)

# Our main model's labels (k=10), to compare against
base = pd.read_csv("clusters.csv", index_col=0, parse_dates=True)["regime"]
base_today_months = base[base == base.iloc[-1]].index     # months in today's regime under k=10


def summarise(k):
    """Re-cluster with k groups and check whether the key results still hold."""
    km = KMeans(n_clusters=k, n_init=50, random_state=42)
    labels = pd.Series(km.fit_predict(z), index=z.index)
    prof = z.groupby(labels).median()

    today = labels.iloc[-1]
    same = labels[labels == today].index

    # Find the equivalent regimes by their fingerprints, not their numbers
    reflation = prof[prof["Inflation"] < 1]["Inflation_chg"].idxmax()   # inflation rising fast, not 1970s-high
    infl_tight = (prof["Inflation"] + prof["Fin_Cond"]).idxmax()         # high inflation + tight conditions

    def avg(cluster, asset):
        months = labels[labels == cluster].index
        return round(fwd3.reindex(months)[asset].mean() * 100, 1)

    return {
        "k": k,
        "today's cluster size (months)": len(same),
        "overlap with k=10 today-regime (%)": round(len(same.intersection(base_today_months)) / len(same) * 100),
        "today: equities next-q %": avg(today, "Equities"),
        "reflation: USD next-q %": avg(reflation, "USD"),
        "reflation: EM equities next-q %": avg(reflation, "EM equities"),
        "infl-tight: equities next-q %": avg(infl_tight, "Equities"),
        "infl-tight: treasuries next-q %": avg(infl_tight, "Treasuries"),
    }


table = pd.DataFrame([summarise(k) for k in [8, 10, 12]]).set_index("k")
print(table.T.to_string())