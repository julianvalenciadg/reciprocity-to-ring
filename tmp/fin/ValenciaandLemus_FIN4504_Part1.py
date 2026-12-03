# -*- coding: utf-8 -*-
"""
FIN 4504 Investments, Investment Project Part I
Investment Screening and Stock Selection
Julian Valencia and Roberto Lemus

Retrieves four financial metrics for 10 stocks with yfinance, applies screening
thresholds, Min-Max normalises each metric, computes an equally weighted composite
score, ranks the stocks, draws the composite bar chart and exports a CSV.
"""

import sys
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import yfinance as yf

# ---------------------------------------------------------------------------
# Step 1: the 10 stocks (edit this list to change the universe)
# ---------------------------------------------------------------------------
TICKERS = sys.argv[1].split(",") if len(sys.argv) > 1 else [
    "JPM", "BAC", "WFC", "C", "GS", "MS", "SCHW", "USB", "PNC", "TFC"
]

# ---------------------------------------------------------------------------
# Step 2: four screening criteria
#   key in yfinance info, display name, threshold, direction, scale to percent?
# ---------------------------------------------------------------------------
CRITERIA = [
    {"key": "trailingPE",               "name": "P/E Ratio",             "threshold": 40,  "op": "<", "higher_better": False, "pct": False},
    {"key": "earningsQuarterlyGrowth",  "name": "EPS Growth YoY (%)",    "threshold": 5,   "op": ">", "higher_better": True,  "pct": True},
    {"key": "returnOnEquity",           "name": "ROE (%)",               "threshold": 10,  "op": ">", "higher_better": True,  "pct": True},
    {"key": "profitMargins",            "name": "Net Profit Margin (%)", "threshold": 10,  "op": ">", "higher_better": True,  "pct": True},
]
WEIGHTS = {c["name"]: 0.25 for c in CRITERIA}   # equal weights, 25% each

# ---------------------------------------------------------------------------
# Step 3: retrieve data
# ---------------------------------------------------------------------------
retrieved = datetime.now().strftime("%Y-%m-%d %H:%M %Z").strip()
rows = []
for t in TICKERS:
    print(f"Downloading {t} ...")
    try:
        info = yf.Ticker(t).info
    except Exception as e:
        print(f"  failed: {e}")
        info = {}
    row = {"Ticker": t, "Company": info.get("shortName"), "Sector": info.get("sector")}
    for c in CRITERIA:
        v = info.get(c["key"])
        if v is not None and c["pct"]:
            v = v * 100
        row[c["name"]] = v
    rows.append(row)

df = pd.DataFrame(rows)
print(f"\nData retrieved {retrieved}\n")
print(df.round(2).to_string(index=False))

missing = df[[c["name"] for c in CRITERIA]].isna().sum()
print("\nMissing values per metric:\n" + missing.to_string())

# ---------------------------------------------------------------------------
# Step 4: apply screening thresholds (missing never counts as a pass)
# ---------------------------------------------------------------------------
for c in CRITERIA:
    col = c["name"]
    if c["op"] == "<":
        df[col + " Pass"] = df[col].notna() & (df[col] < c["threshold"])
    else:
        df[col + " Pass"] = df[col].notna() & (df[col] > c["threshold"])
df["Criteria Passed"] = df[[c["name"] + " Pass" for c in CRITERIA]].sum(axis=1).astype(int)

# ---------------------------------------------------------------------------
# Step 5: Min-Max normalisation and composite score
#   missing -> 0; constant column -> 0 (avoid divide by zero)
# ---------------------------------------------------------------------------
def minmax(series, higher_better):
    s = series.dropna()
    if s.empty or s.max() == s.min():
        return pd.Series(0.0, index=series.index)
    if higher_better:
        out = (series - s.min()) / (s.max() - s.min())
    else:
        out = (s.max() - series) / (s.max() - s.min())
    return out.fillna(0.0)

score_cols = []
for c in CRITERIA:
    sc = c["name"] + " Score"
    df[sc] = minmax(df[c["name"]], c["higher_better"])
    score_cols.append(sc)

df["Composite Score"] = sum(df[c["name"] + " Score"] * WEIGHTS[c["name"]] for c in CRITERIA)
df = df.sort_values("Composite Score", ascending=False).reset_index(drop=True)
df["Rank"] = range(1, len(df) + 1)

# ---------------------------------------------------------------------------
# Step 6: results table, chart, CSV
# ---------------------------------------------------------------------------
results = df[["Rank", "Ticker", "Company", "Criteria Passed", "Composite Score"]].copy()
results["Composite Score"] = results["Composite Score"].round(3)
print("\nScreening and ranking results:\n")
print(results.to_string(index=False))

fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(df["Ticker"], df["Composite Score"], color="#782F40")
ax.set_title("Composite Screening Score by Stock")
ax.set_ylabel("Composite score (0 to 1)")
ax.set_xlabel("Ticker")
ax.set_ylim(0, 1)
for i, v in enumerate(df["Composite Score"]):
    ax.text(i, v + 0.01, f"{v:.3f}", ha="center", fontsize=9)
plt.tight_layout()
plt.savefig("composite_scores.png", dpi=200)

df["Data Retrieved"] = retrieved
df.to_csv("stock_rankings.csv", index=False)

# ---------------------------------------------------------------------------
# Step 7: top three
# ---------------------------------------------------------------------------
print("\nTop three by composite score:")
print(df.head(3)[["Rank", "Ticker", "Company", "Criteria Passed", "Composite Score"]].round(3).to_string(index=False))
print("\nSaved: stock_rankings.csv, composite_scores.png")
