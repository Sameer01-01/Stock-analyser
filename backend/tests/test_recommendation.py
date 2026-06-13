import pytest
from app.ml.ensemble.recommender import EnsembleRecommender

def test_ensemble_recommendations():
    recommender = EnsembleRecommender()
    
    # 1. Test Strong Buy Consensus
    buy_res = recommender.recommend(
        xgb_proba=[0.05, 0.15, 0.80], # 80% BUY prob
        lstm_direction=0.75,         # Upward probability
        sentiment_score=0.70,        # Positive sentiment
        fundamental_score=85.0,      # Strong fundamental score
        institutional_score=0.5      # FII net buying
    )
    assert buy_res["recommendation"] == "BUY"
    assert buy_res["confidence"] > 50.0
    
    # 2. Test Strong Sell Consensus
    sell_res = recommender.recommend(
        xgb_proba=[0.75, 0.15, 0.10], # 75% SELL prob
        lstm_direction=0.20,         # Downward probability
        sentiment_score=-0.80,       # Negative sentiment
        fundamental_score=20.0,      # Weak fundamentals
        institutional_score=-0.6     # FII net selling
    )
    assert sell_res["recommendation"] == "SELL"
    assert sell_res["confidence"] > 50.0

    # 3. Test Sideways/HOLD consensus
    hold_res = recommender.recommend(
        xgb_proba=[0.30, 0.40, 0.30], # HOLD prob dominates or neutral
        lstm_direction=0.50,
        sentiment_score=0.0,
        fundamental_score=50.0,
        institutional_score=0.0
    )
    assert hold_res["recommendation"] == "HOLD"
