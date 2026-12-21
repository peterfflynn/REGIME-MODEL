# Model assumptions and stress test

## 1. US data as a proxy for G7
**What I did**
All the macro variables are US-only (from FRED), rather than G7 aggregates as typically used in a model

**Why it's reasonable:**
    Practical: free, monthly, consistent data back to the 1970s. G7 versions are patchier or behind paywalls.
    The US drives the global cycle: it's the largest economy, the Fed effectively sets global financial conditions (through the dollar and global rates), and US equities are about 60% of world equity market value
    G7 data is heavily US-weighted anyway, so a G7 aggregate and US data usually move together
    The regimes look sensible: they line up with known global episodes (1970s inflation, 2008, 2020)

**What it could miss:**
    Periods when the US and the rest of the world diverge. For example: the European debt crisis in 2011-12 (Europe in trouble, the US fine), Japan's lost decades, Europe's 2022 energy shock (wrose inflation than the US), China's 2015 slowdown.
    In those periods our model may put the world in the wrong regime, and that matters most for the non-US assets (international and EM equities, the USD), whose performance depends on the rest of the world's cycle, not just America's

**How could improve/test**
    Use OECD leading indicators and G7 CPI and compare with US data series
    Or build regimes with G7 input and check how often they agree with US version

## 2. Sample Period
**What I did**
    Used 664 months, from April 1971 to October 2026. The start date is set by the data: the financial conditions index (NFCI) begins in 1971, and the first few months are lost because year-onyear inflation and the 3-month changes need history to calculate. The ned date is simplay the latest month where all 7 variables are available.

**Why it's reasonable:**
    Covers many different environments: 1970s inflation, the Volcker recessions, the 1987 crash, the 1990s boom etc.
    More history means more regimes are presented. Without the 1970's there'd be almost no stagflation in the data

**What it could miss:**
1. The economy has changed: The 1970's had no inflation targeting, a less independent and less credibled Fed, much higher oil dependence, a heavily regulated financial system, and the gold standard had only just ended. So the rare regimes, esppecially stagflation, are almost entirely 1970s data and describe a different world.
2. The 1970s pull the averages up, which affects how today looks. Average US inflation over 1971-2026 is about 4%, boosted by the 1970s
    So today's inflation of about 3.5% looks slightly below average to the model, even though it's well above the Fed's 2% target.
3. This impacts the model, and is why the current market is classified as Normal. If the sample started in 1990, average inflation would be about 2.6%, today's 3.5% would look above average, and the model might lean towards reflation instead
4. Relationships between assets change over time. For example, stocks and bonds moved together before about 2000, moved opposite from 2000 to 2021, and have moved together again since 2022. A long sample averages across those different eras.

**How could improve/test**
    Rerun the model with sample starting in 1985 or 1990 and check if today is still considered normal
    The out of sample test partly helps already, sinc each year only used data up to that point.

## 3. Inflation measure (headline CPI, year on year)
**What I did**
Used headline CPI and calculated YoY % change each month. (YoY inflation % = CPI this month/CPI same month last year -1 x 100)

**Why it's reasonable:**
Long, consistent, monthly history back well before 1971
It the most widely followed inflation number, and it's what household, markets and the media react to
Year on year smooths the noise and removes any leftover seasonal patterns. Monthly CPI  changes are very jumpy

**What it could miss:**
1. Headline vs core. Headline includes food and energy, so oil shocks drive it heavily. That's useful, since supply shocks like the 1970s and 2022 are part of what defines a regime, but it can also make a temporary oil spike look like an inflation regime. For example, mid-2008 headline CPI hit about 5.6% because of $140 oil, just before the crisis. Core CPI (excluding food and energy) reflects underlying inflation better.
2. CPI isn't what the Fed targets. The Fed targets PCE inflation, which typically runs a bit lower than CPI (around 0.3–0.5 points) because it's measured differently. Since the Fed's reaction drives markets, PCE arguably matters more.
3. The way CPI is measured changed over time. Before 1983, CPI measured housing costs partly using mortgage interest rates, so when the Fed raised rates to fight inflation, measured inflation went up. That exaggerated late-1970s and early-1980s inflation compared with today's method. So part of the gap between "1970s inflation" and "today's inflation" in our data is measurement, not economics.
4. Year-on-year looks backward. It reflects the last 12 months, so it lags turning points by months. It also has base effects: inflation can fall simply because a big rise from a year ago drops out of the calculation (much of 2023's decline was this). Our 3-month change variable partly captures momentum, but it's still built on a lagging number.
No inflation expectations. Markets react to where inflation is expected to go, not only where it's been. Market expectations only exist from 1997, which is why we didn't include them, but it's a real gap


**How could improve/test**

