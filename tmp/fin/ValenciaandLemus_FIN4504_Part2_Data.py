# -*- coding: utf-8 -*-
"""
FIN 4504 Investments, Investment Project Part II
Historical Risk and Return Analysis: data collection
Julian Valencia and Roberto Lemus

Downloads monthly adjusted closing prices for the S&P 500, Alphabet, Walmart and
NVIDIA from Yahoo Finance (yfinance), and the 3-month Treasury bill rate (TB3MS)
from FRED. Saves both to CSV. All return and portfolio calculations are done in
the Excel workbook, as the assignment requires.
"""

import io
import urllib.request

import pandas as pd
import yfinance as yf

TICKERS = ["^GSPC", "GOOG", "WMT", "NVDA"]
START = "2018-12-01"   # December 2018 price is needed for the January 2019 return
END = "2026-09-01"     # exclusive, so the last month is August 2026

# Step 1: monthly adjusted closing prices (dividends and splits included)
prices = yf.download(TICKERS, start=START, end=END, interval="1mo",
                     auto_adjust=True, progress=False)["Close"][TICKERS]
prices.index = pd.to_datetime(prices.index).to_period("M").to_timestamp()
prices.to_csv("prices_monthly.csv")

# Step 2: 3-month Treasury bill rate, monthly average, annualized percent
url = ("https://fred.stlouisfed.org/graph/fredgraph.csv"
       "?id=TB3MS&cosd=2019-01-01&coed=2026-08-01")
tbill = pd.read_csv(io.StringIO(urllib.request.urlopen(url).read().decode()))
tbill.to_csv("tb3ms.csv", index=False)

print(f"{len(prices)} monthly prices, {len(prices) - 1} monthly returns")
print(f"{len(tbill)} monthly T-bill observations")
