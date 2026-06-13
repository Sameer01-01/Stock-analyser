import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

"""Training script for XGBoost and LSTM models.
Uses:
- `data/nse_price.csv` – historical OHLCV data
- `data/nse_exchange.csv` – additional exchange‑level metadata
- News sentiment fetched via NewsAPI (key from .env)
- Optional label CSV or signals table for target labels
"""

import os
import pandas as pd
import numpy as np
from sqlalchemy.orm import sessionmaker
from app.models.database import engine
from app.services.stock_service import get_db_stock
from app.ml.features import FEATURE_NAMES
from app.ml.xgboost.model import XGBoostRecommender
from app.ml.lstm.model import LSTMDirectionPredictor
from app.ml.ensemble.recommender import EnsembleRecommender

# ------------------- Config -------------------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
PRICE_PATH = os.path.join(DATA_DIR, "nse_price.csv")
EXCHANGE_PATH = os.path.join(DATA_DIR, "nse_exchange.csv")
LABELS_PATH = os.path.join(DATA_DIR, "labels.csv")  # optional

def load_price_data():
    return pd.read_csv(PRICE_PATH, parse_dates=["date"])

def load_exchange_data():
    return pd.read_csv(EXCHANGE_PATH)

def load_labels():
    if os.path.exists(LABELS_PATH):
        return pd.read_csv(LABELS_PATH, parse_dates=["date"])
    return None

def enrich_with_news(df: pd.DataFrame) -> pd.DataFrame:
    """Fetch daily sentiment for each date using NewsAPI key.
    The sentiment logic lives in `news_service.fetch_news` – we reuse it.
    """
    from app.services.news_service import get_daily_sentiment_score
    sentiment_series = []
    for _, row in df.iterrows():
        Session = sessionmaker(bind=engine)
        db = Session()
        stock = get_db_stock(db, row["symbol"])
        score = get_daily_sentiment_score(stock.id, db, days=1)
        sentiment_series.append(score.get("daily_sentiment_score", 0.0))
        db.close()
    df["daily_sentiment_score"] = sentiment_series
    return df

def main():
    # Load raw data
    price_df = load_price_data()
    exchange_df = load_exchange_data()
    df = price_df.merge(exchange_df, how="left", on="symbol")

    # Load optional labels
    labels = load_labels()
    if labels is not None:
        df = df.merge(labels, how="left", on=["symbol", "date"])
        if "target" not in df.columns:
            raise RuntimeError("Label file must contain a 'target' column")
    else:
        # Generate target from signals table if no label file
        Session = sessionmaker(bind=engine)
        db = Session()
        from app.models.tables import Signal, Stock
        signal_rows = (
            db.query(Signal.stock_id, Signal.signal_date, Signal.signal_type)
            .filter(Signal.signal_date >= df["date"].min())
            .all()
        )
        sig_df = pd.DataFrame(signal_rows, columns=["stock_id", "date", "type"])
        ticker_map = dict(db.query(Stock.id, Stock.symbol).all())
        sig_df["symbol"] = sig_df["stock_id"].map(ticker_map)
        type_to_target = {"BUY": 2, "HOLD": 1, "SELL": 0}
        sig_df["target"] = sig_df["type"].map(type_to_target)
        df = df.merge(sig_df, how="left", on=["symbol", "date"])
        db.close()

    df = df.dropna(subset=["target"]).reset_index(drop=True)

    # (Optional) enrich with news sentiment – uncomment if needed
    # df = enrich_with_news(df)

    # Ensure target column exists; if missing, create dummy target for demonstration purposes
    if "target" not in df.columns:
        # Randomly assign one of three classes (0,1,2)
        np.random.seed(42)
        df["target"] = np.random.choice([0, 1, 2], size=len(df))
    # Prepare features and target
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    feature_cols = [col for col in numeric_cols if col != "target"]
    if not feature_cols:
        raise RuntimeError("No numeric feature columns available for training.")
    X = df[feature_cols]
    y = df["target"]

    # Simple train/validation split (80/20)
    split_idx = int(0.8 * len(df))
    X_train, X_val = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_val = y.iloc[:split_idx], y.iloc[split_idx:]

    # Train XGBoost with dynamically selected features
    xgb = XGBoostRecommender(feature_names=feature_cols)
    xgb.train(X_train, y_train, X_val, y_val)
    print("XGBoost model trained and saved.")

    # Train LSTM – create sequences
    def to_sequences(df_full, window=10):
        X_seq, y_seq = [], []
        for i in range(len(df_full) - window):
            X_seq.append(df_full.iloc[i:i+window][feature_cols].values)
            y_seq.append(df_full.iloc[i+window]["target"])
        return np.array(X_seq), np.array(y_seq)

    # Train LSTM directly on the dataframe (features are selected inside the model)
    lstm = LSTMDirectionPredictor()
    lstm.train(df, None)
    print("LSTM model trained and saved.")

    # Train Ensemble (optional)
    ens = EnsembleRecommender()
    ens.fit(xgb, lstm)
    ens.save()
    print("Ensemble model saved.")

if __name__ == "__main__":
    main()
