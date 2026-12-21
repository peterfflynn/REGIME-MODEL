import pandas as pd
import yfinance as yf

from fredapi import Fred
from keys import FRED_API_KEY

fred = Fred(api_key=FRED_API_KEY)

def get_fred(series_id):
    """Download a FRED series via the official API."""
    s = fred.get_series(series_id)
    s.name = series_id
    return s

# Downloading economic data
CPI = get_fred("CPIAUCSL").asfreq("MS").interpolate(limit=2) # Consumer Price Index for All Urban Consumer: All Items in US City Average
CFNAI = get_fred("CFNAI").asfreq("MS").interpolate(limit=2) # Chicago Fed National Activithy Index
NFCI = get_fred ("NFCI") # Chicago Fed National Financial Conditions Index (positive means tighter than avg, negative means looser)

spx = yf.download("^GSPC", start="1960-01-01", auto_adjust=True)["Close"].squeeze()

macro = pd.DataFrame ({
    "Inflation": CPI.pct_change(12) * 100, # YoY inflation in %
    "Growth": CFNAI.rolling(3).mean(), # 3 Month Average
    "Fin_Cond": NFCI.resample("MS").mean(), # MS = Month Start
})

# Risk Appetite
daily_returns = spx.pct_change()
realised_vol = daily_returns.rolling(21).std() * (252 ** 0.5) * 100
macro["vol"] = realised_vol.resample("MS").last()

for col in ["Inflation", "Growth", "Fin_Cond"]:
    macro[f"{col}_chg"] = macro[col].diff(3)

macro = macro.dropna()
print(macro.head())
print(macro.tail())
print(macro.shape)

recession = get_fred("USREC")   # 1 = NBER recession month, 0 = not
macro.to_csv("macro.csv")
recession.to_csv("recession.csv")
print("Saved macro.csv and recession.csv")







