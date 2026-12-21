import pandas as pd
import numpy as np
import yfinance as yf
from fredapi import Fred
from keys import FRED_API_KEY

fred = Fred(api_key=FRED_API_KEY)
regimes = pd.read_csv("clusters.csv", index_col=0, parse_dates=True)["regime"]

def monthly_close(ticker):
    """Month-end price from Yahoo Finance, labelled on the 1st of the month."""
    px = yf.download(ticker, start="1970-01-01", auto_adjust=True, progress=False)["Close"].squeeze()
    return px.resample("MS").last()

def bond_return(yld, duration=7):
    """Approximate monthly bond return from yields: income minus duration x yield change."""
    return yld.shift(1) / 1200 - duration * yld.diff() / 100

# --- 1. Asset data ---
spx = monthly_close("^GSPC")      # US equities, full history
gold = monthly_close("GC=F")      # gold futures, ~2000 onwards
eafe = monthly_close("EFA")       # developed ex-US equities, 2001 onwards
em = monthly_close("EEM")         # emerging market equities, 2003 onwards

tbill = fred.get_series("TB3MS").asfreq("MS")               # cash
y10 = fred.get_series("GS10").asfreq("MS")                  # 10-year Treasury yield
baa = fred.get_series("BAA").asfreq("MS")                   # Moody's Baa corporate bond yield
oil = fred.get_series("WTISPLC").asfreq("MS")               # WTI oil
usd = fred.get_series("DTWEXBGS").resample("MS").mean()     # broad USD index, 2006 onwards

# --- 2. Monthly returns ---
rets = pd.DataFrame({
    "Equities": spx.pct_change(),
    "Treasuries": bond_return(y10),
    "Credit": bond_return(baa),
    "Oil": oil.pct_change(),
    "Gold": gold.pct_change(),
    "USD": usd.pct_change(),
    "Intl equities": eafe.pct_change(),
    "EM equities": em.pct_change(),
})
cash = tbill.shift(1) / 1200
excess = rets.sub(cash, axis=0)
excess["USD"] = rets["USD"]       # currency: use the spot change, not excess over cash

# --- 3. Line up each regime with the returns 2 months later ---
LAG = 2
fwd = excess.shift(-LAG)
data = fwd.join(regimes, how="inner")
data = data[data["regime"].notna()]   # keep months with missing assets (shorter histories)

# --- 4. Statistics by regime ---
assets = list(rets.columns)
g = data.groupby("regime")

def sharpe(x):
    return x.mean() / x.std() * np.sqrt(12)

sharpe_tbl = g[assets].agg(sharpe).round(2)
sharpe_tbl.loc["Unconditional"] = data[assets].agg(sharpe).round(2)
count_tbl = g[assets].count()

pd.set_option("display.width", 200)
print("Sharpe ratio by regime:")
print(sharpe_tbl)
print("\nNumber of months behind each figure:")
print(count_tbl)

sharpe_tbl.to_csv("sharpe_by_regime.csv")

count_tbl.loc["Unconditional"] = data[assets].count()
count_tbl.to_csv("counts_by_regime.csv")

