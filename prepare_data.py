# prepare_data.py
"""Concatenate NSE CSV files from the uploaded archive into a single price CSV and generate a simple exchange CSV.
The script reads all CSVs in `data/archive (1)`, drops the first unnamed index column, renames columns to match the expected schema,
and writes `data/nse_price.csv`. It also creates `data/nse_exchange.csv` with unique symbols and a static exchange name.
"""

import os
import pandas as pd

# Root directory of the project
ROOT_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_DIR = os.path.join(ROOT_DIR, "data")
ARCHIVE_DIR = os.path.join(DATA_DIR, "archive (1)")

def get_csv_files():
    return [os.path.join(ARCHIVE_DIR, f) for f in os.listdir(ARCHIVE_DIR) if f.lower().endswith('.csv')]

def load_and_normalize(path):
    # CSVs have an extra leading column (index) – drop it if present
    df = pd.read_csv(path)
    # Drop the first column if its name is empty or numeric and not needed
    if df.columns[0] in ["Unnamed: 0", ""] or df.columns[0].isdigit():
        df = df.iloc[:, 1:]
    # Expected columns: Date, High, Low, Open, Close, Volume, Adj Close, SYMBOL
    # Align to lower‑case names used by training script
    df = df.rename(columns={
        "Date": "date",
        "High": "high",
        "Low": "low",
        "Open": "open",
        "Close": "close",
        "Volume": "volume",
        "Adj Close": "adj_close",
        "SYMBOL": "symbol"
    })
    # Ensure required columns exist
    required = ["date", "high", "low", "open", "close", "volume", "symbol"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns {missing} in {path}")
    return df[required]

def main():
    csv_files = get_csv_files()
    if not csv_files:
        raise FileNotFoundError("No CSV files found in the archive directory.")
    # Concatenate all files
    frames = [load_and_normalize(p) for p in csv_files]
    full_df = pd.concat(frames, ignore_index=True)
    # Convert date column to datetime for consistency
    full_df["date"] = pd.to_datetime(full_df["date"], errors='coerce')
    # Drop rows with invalid dates
    full_df = full_df.dropna(subset=["date"])
    # Write the combined price data
    price_path = os.path.join(DATA_DIR, "nse_price.csv")
    full_df.to_csv(price_path, index=False)
    print(f"Wrote combined price data to {price_path} ({len(full_df)} rows)")
    # Create exchange metadata – just a mapping of symbol to exchange name
    exchange_df = pd.DataFrame({"symbol": full_df["symbol"].unique(), "exchange": "NSE"})
    exchange_path = os.path.join(DATA_DIR, "nse_exchange.csv")
    exchange_df.to_csv(exchange_path, index=False)
    print(f"Wrote exchange metadata to {exchange_path} ({len(exchange_df)} symbols)")

if __name__ == "__main__":
    main()
