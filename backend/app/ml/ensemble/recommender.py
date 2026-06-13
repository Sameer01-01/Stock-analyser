import os
import pickle
import pandas as pd

class EnsembleRecommender:
    WEIGHTS = {
        "xgboost": 0.40,
        "lstm": 0.30,
        "sentiment": 0.15,
        "fundamental": 0.10,
        "institutional": 0.05,
    }
    
    THRESHOLDS = {
        "BUY": 0.60,
        "SELL": 0.40,
    }
    
    def recommend(
        self,
        xgb_proba: list,        # [sell_prob, hold_prob, buy_prob]
        lstm_direction: float,   # 0.0 to 1.0 (upward prob)
        sentiment_score: float,  # -1.0 to 1.0
        fundamental_score: float, # 0 to 100 (normalized to 0-1)
        institutional_score: float # -1.0 to 1.0 (e.g. normalized holdings change)
    ) -> dict:
        
        # Convert each signal to a 0-1 bullish score
        # xgb_proba should be [sell, hold, buy]. If it is a numpy array or list:
        xgb_bull_score = xgb_proba[2] if len(xgb_proba) > 2 else 0.5
        lstm_bull_score = lstm_direction
        sentiment_bull = (sentiment_score + 1) / 2
        fundamental_bull = fundamental_score / 100
        institutional_bull = (institutional_score + 1) / 2
        
        # Weighted composite score
        composite = (
            self.WEIGHTS["xgboost"] * xgb_bull_score +
            self.WEIGHTS["lstm"] * lstm_bull_score +
            self.WEIGHTS["sentiment"] * sentiment_bull +
            self.WEIGHTS["fundamental"] * fundamental_bull +
            self.WEIGHTS["institutional"] * institutional_bull
        )
        
        # Map to recommendation
        if composite >= self.THRESHOLDS["BUY"]:
            recommendation = "BUY"
        elif composite <= self.THRESHOLDS["SELL"]:
            recommendation = "SELL"
        else:
            recommendation = "HOLD"
            
        confidence = round(abs(composite - 0.5) * 200, 1)  # 0-100%
        # Clamp confidence to [0, 100] just in case
        confidence = max(0.0, min(100.0, confidence))
        
        return {
            "recommendation": recommendation,
            "confidence": confidence,
            "composite_score": round(composite, 4),
            "component_scores": {
                "xgboost": round(xgb_bull_score, 4),
                "lstm": round(lstm_bull_score, 4),
                "sentiment": round(sentiment_bull, 4),
                "fundamental": round(fundamental_bull, 4),
                "institutional": round(institutional_bull, 4),
            }
        }
    def __init__(self):
        self.xgb_model = None
        self.lstm_model = None

    def fit(self, xgb_model, lstm_model):
        """Store trained sub‑models for later use.
        Args:
            xgb_model (XGBoostRecommender): Trained XGBoost model.
            lstm_model (LSTMDirectionPredictor): Trained LSTM model.
        """
        self.xgb_model = xgb_model
        self.lstm_model = lstm_model
        return self

    def save(self, filepath=None):
        """Serialize the ensemble to disk.
        If *filepath* is None, saves to the default 'ensemble.pkl' in the current
        working directory.
        """
        if filepath is None:
            filepath = os.path.join(os.getcwd(), 'ensemble.pkl')
        with open(filepath, 'wb') as f:
            pickle.dump(self, f)
        print(f"Ensemble model saved to {filepath}")
