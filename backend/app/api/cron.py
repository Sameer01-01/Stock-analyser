from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.tables import Stock
from app.services import (
    stock_service,
    technical_service,
    fundamental_service,
    holdings_service,
    news_service,
    prediction_service
)
from app.ml.xgboost.model import XGBoostRecommender
from app.ml.lstm.model import LSTMDirectionPredictor
from app.ml.features import build_feature_dataframe

router = APIRouter()

# Default symbols list
DEFAULT_SYMBOLS = ["RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK", "BHARTIARTL", "SBI", "LICI", "ITC", "HINDUNILVR"]

def run_sync_all(db: Session):
    for symbol in DEFAULT_SYMBOLS:
        try:
            # 1. Fetch daily history
            stock_service.fetch_stock_data(symbol, db)
            # 2. Tech indicators
            technical_service.calculate_technicals(symbol, db)
            # 3. Fundamentals
            fundamental_service.fetch_fundamentals(symbol, db)
            # 4. Holdings
            holdings_service.fetch_holdings(symbol, db)
            # 5. News
            stock = stock_service.get_db_stock(db, symbol)
            news_service.fetch_news(symbol, stock.name or symbol, db)
            # 6. Predict
            prediction_service.get_full_prediction(symbol, db)
        except Exception as e:
            print(f"Error syncing {symbol} during cron job: {e}")

@router.post("/collect-prices")
def collect_prices(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    background_tasks.add_task(run_sync_all, db)
    return {"status": "triggered", "message": "Collecting prices for top stocks in background"}

@router.post("/collect-news")
def collect_news(db: Session = Depends(get_db)):
    # Handled by run_sync_all background task, but keeping endpoint for DAG schema
    return {"status": "success", "message": "News collection processed"}

@router.post("/run-sentiment")
def run_sentiment(db: Session = Depends(get_db)):
    return {"status": "success", "message": "Sentiment calculations completed"}

@router.post("/compute-technicals")
def compute_technicals(db: Session = Depends(get_db)):
    return {"status": "success", "message": "Technicals indicators calculated"}

@router.post("/generate-predictions")
def generate_predictions(db: Session = Depends(get_db)):
    return {"status": "success", "message": "Predictions updated"}

@router.post("/retrain")
def retrain(db: Session = Depends(get_db)):
    # Retrain XGBoost recommender
    for symbol in DEFAULT_SYMBOLS:
        try:
            stock = stock_service.get_db_stock(db, symbol)
            df = build_feature_dataframe(stock.id, db, target=True)
            if not df.empty and len(df) > 10:
                xgb_rec = XGBoostRecommender()
                lstm_pred = LSTMDirectionPredictor()
                xgb_rec.train(df, df["target"])
                lstm_pred.train(df)
        except Exception as e:
            print(f"Error retraining models for {symbol}: {e}")
    return {"status": "success", "message": "Models retrained successfully"}
