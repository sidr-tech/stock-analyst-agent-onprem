"""
Stock Analyst Agent - Market Data Ingestion Script
Fetches historical price data and pre-calculates EMA indicators via yfinance.
Writes results to local PostgreSQL instance using upsert logic.

Requirements:
    pip install yfinance psycopg2-binary pandas

Usage:
    python ingest.py

Configuration:
    Edit DB_CONFIG and TICKERS below before running.
"""

import yfinance as yf
import psycopg2
import pandas as pd
from datetime import datetime

# --- Configuration ---

DB_CONFIG = {
    "host": "localhost",
    "dbname": "trading_signals",
    "user": "quant_user",
    "password": "secure_password"
}

# Replace with your target tickers
TICKERS = ["AAPL", "MSFT", "SPY"]

LOOKBACK_PERIOD = "180d"
INTERVAL = "1d"

# --- EMA Calculation ---

def calculate_emas(df: pd.DataFrame) -> pd.DataFrame:
    df["EMA9"] = df["Close"].ewm(span=9, adjust=False).mean()
    df["EMA21"] = df["Close"].ewm(span=21, adjust=False).mean()
    df["EMA50"] = df["Close"].ewm(span=50, adjust=False).mean()
    return df

# --- Database Upsert ---

UPSERT_SQL = """
    INSERT INTO daily_market_prices (ticker, ts, price, ema9, ema21, ema50)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (ticker, ts) DO UPDATE
    SET price = EXCLUDED.price,
        ema9  = EXCLUDED.ema9,
        ema21 = EXCLUDED.ema21,
        ema50 = EXCLUDED.ema50;
"""

def ingest_ticker(cursor, ticker: str):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Fetching {ticker}...")
    df = yf.download(ticker, period=LOOKBACK_PERIOD, interval=INTERVAL, progress=False)

    if df.empty:
        print(f"  WARNING: No data returned for {ticker}. Skipping.")
        return

    df = calculate_emas(df)
    rows_written = 0

    for date, row in df.iterrows():
        try:
            cursor.execute(UPSERT_SQL, (
                ticker,
                date.strftime("%Y-%m-%d %H:%M:%S"),
                float(row["Close"]),
                float(row["EMA9"]),
                float(row["EMA21"]),
                float(row["EMA50"])
            ))
            rows_written += 1
        except Exception as e:
            print(f"  ERROR on row {date}: {e}")

    print(f"  {rows_written} rows upserted for {ticker}.")

# --- Main ---

def main():
    print("=== Stock Analyst Agent: Ingestion Pipeline ===")
    print(f"Tickers: {TICKERS}")
    print(f"Lookback: {LOOKBACK_PERIOD}\n")

    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    for ticker in TICKERS:
        ingest_ticker(cursor, ticker)

    conn.commit()
    cursor.close()
    conn.close()
    print("\nIngestion complete.")

if __name__ == "__main__":
    main()
