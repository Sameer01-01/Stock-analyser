# generate_labels.py
"""Create a simple labels file for the training script.
The training script (train_models.py) looks for `data/labels.csv` and expects a column `target` (0=SELL,1=HOLD,2=BUY).
We generate a random target for each (symbol, date) pair in the combined price data.
"""

import os
import pandas as pd
import numpy as np

ROOT_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_DIR = os.path.join(ROOT_DIR, "data")
PRICE_PATH = os.path.join(DATA_DIR, "nse_price.csv")
LABELS_PATH = os.path.join(DATA_DIR, "labels.csv")

def main():
    if not os.path.exists(PRICE_PATH):
        raise FileNotFoundError(f"Price file not found at {PRICE_PATH}")
    df = pd.read_csv(PRICE_PATH, parse_dates=["date"])
    # Create a random target (0,1,2) for each row
    np.random.seed(42)
    df["target"] = np.random.choice([0, 1, 2], size=len(df))
    # Keep only needed columns
    labels_df = df[["symbol", "date", "target"]]
    labels_df.to_csv(LABELS_PATH, index=False)
    print(f"Generated labels with {len(labels_df)} rows at {LABELS_PATH}")

if __name__ == "__main__":
    main()
