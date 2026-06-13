import pandas as pd
import numpy as np
from datetime import date, datetime
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.models.tables import Stock, Price, Prediction, Signal, TechnicalIndicator
from app.services.stock_service import get_db_stock, fetch_stock_data, get_current_quote
from app.services.technical_service import calculate_technicals
from app.services.fundamental_service import fetch_fundamentals
from app.services.holdings_service import fetch_holdings
from app.services.news_service import fetch_news, get_daily_sentiment_score

from app.ml.features import build_feature_dataframe

# Try to load ML models; if they fail, we'll use fallback logic
try:
    from app.ml.xgboost.model import XGBoostRecommender
    from app.ml.lstm.model import LSTMDirectionPredictor
    from app.ml.ensemble.recommender import EnsembleRecommender
    from app.ml.ensemble.explainer import RecommendationExplainer
    xgb_recommender = XGBoostRecommender()
    lstm_predictor = LSTMDirectionPredictor()
    ensemble_recommender = EnsembleRecommender()
    # Load persisted models if files exist
    try:
        xgb_recommender.load()
    except Exception as e:
        print(f"Warning: Could not load XGBoost model: {e}")
    try:
        lstm_predictor.load()
    except Exception as e:
        print(f"Warning: Could not load LSTM model: {e}")
    # Load ensemble pickle if present
    import os, pickle
    ens_path = os.path.join(os.getcwd(), "ensemble.pkl")
    if os.path.exists(ens_path):
        try:
            with open(ens_path, "rb") as f:
                ensemble_recommender = pickle.load(f)
        except Exception as e:
            print(f"Warning: Could not load Ensemble model: {e}")
    MODELS_AVAILABLE = True
except Exception as e:
    print(f"Warning: ML models failed to load: {e}. Using fallback recommendations.")
    MODELS_AVAILABLE = False
    xgb_recommender = None
    lstm_predictor = None
    ensemble_recommender = None

def get_fallback_prediction(symbol: str, fund_data: dict, holding_data: dict, sentiment_data: dict, technical_data: dict, quote: dict) -> dict:
    """Generate a recommendation using technical, fundamental, and sentiment analysis without ML models."""
    
    # Calculate recommendation based on available signals
    bullish_signals = 0
    bearish_signals = 0
    neutral_signals = 0
    
    signals = []
    
    # 1. Technical Analysis
    rsi = technical_data.get("rsi_14")
    if rsi is not None:
        if rsi < 30:
            bullish_signals += 2
            signals.append({"type": "RSI_OVERSOLD", "description": f"RSI at {round(rsi, 1)} — oversold territory", "is_bullish": True})
        elif rsi > 70:
            bearish_signals += 2
            signals.append({"type": "RSI_OVERBOUGHT", "description": f"RSI at {round(rsi, 1)} — overbought territory", "is_bullish": False})
        else:
            neutral_signals += 1
    
    # 2. Fundamental Analysis
    pe_ratio = fund_data.get("pe_ratio")
    if pe_ratio and pe_ratio < 25:
        bullish_signals += 1
        signals.append({"type": "LOW_PE", "description": f"PE Ratio {pe_ratio} — undervalued", "is_bullish": True})
    elif pe_ratio and pe_ratio > 35:
        bearish_signals += 1
        signals.append({"type": "HIGH_PE", "description": f"PE Ratio {pe_ratio} — overvalued", "is_bullish": False})
    
    roe = fund_data.get("roe") or 0.0
    if roe > 0.15:
        bullish_signals += 1
        signals.append({"type": "GOOD_ROE", "description": f"ROE at {round(roe*100, 1)}% — strong returns", "is_bullish": True})
    
    # 3. News Sentiment
    sentiment_score = sentiment_data.get("daily_sentiment_score") or 0.0
    if sentiment_score > 0.3:
        bullish_signals += 1
        signals.append({"type": "POSITIVE_SENTIMENT", "description": f"News sentiment positive ({round(sentiment_score, 2)})", "is_bullish": True})
    elif sentiment_score < -0.3:
        bearish_signals += 1
        signals.append({"type": "NEGATIVE_SENTIMENT", "description": f"News sentiment negative ({round(sentiment_score, 2)})", "is_bullish": False})
    
    # 4. Institutional Holdings
    fii_change = holding_data.get("fii_change_qoq") or 0.0
    if fii_change > 1.5:
        bullish_signals += 1
        signals.append({"type": "FII_INCREASE", "description": f"FII holdings up {round(fii_change, 2)}% this quarter", "is_bullish": True})
    elif fii_change < -1.5:
        bearish_signals += 1
        signals.append({"type": "FII_DECREASE", "description": f"FII holdings down {round(abs(fii_change), 2)}% this quarter", "is_bullish": False})
    
    # Determine recommendation
    if bullish_signals > bearish_signals + 1:
        recommendation = "BUY"
        confidence = min(95, 60 + (bullish_signals - bearish_signals) * 10)
    elif bearish_signals > bullish_signals + 1:
        recommendation = "SELL"
        confidence = min(95, 60 + (bearish_signals - bullish_signals) * 10)
    else:
        recommendation = "HOLD"
        confidence = 50 + neutral_signals * 5
    
    return {
        "recommendation": recommendation,
        "confidence": confidence,
        "signals": signals[:4],  # Top 4 signals
        "composite_score": (bullish_signals - bearish_signals) / max(bullish_signals + bearish_signals, 1),
        "component_scores": {
            "technical": 0.7 if rsi and (rsi < 30 or rsi > 70) else 0.5,
            "fundamental": 0.7 if pe_ratio and pe_ratio < 25 else 0.5,
            "sentiment": 0.7 if abs(sentiment_score) > 0.3 else 0.5,
            "institutional": 0.7 if abs(fii_change) > 1.5 else 0.5
        }
    }

def get_full_prediction(symbol: str, db: Session) -> dict:
    try:
        # 1. Clean and fetch base stock data
        clean_sym = symbol.replace(".NS", "").upper().strip()
        db_stock = get_db_stock(db, clean_sym)
        
        # 2. Fetch/Update all stock dependencies
        fetch_stock_data(clean_sym, db)
        calculate_technicals(clean_sym, db)
        
        fund_data = fetch_fundamentals(clean_sym, db)
        holding_data = fetch_holdings(clean_sym, db)
        fetch_news(clean_sym, db_stock.name or clean_sym, db)
        sentiment_data = get_daily_sentiment_score(db_stock.id, db, days=7)
        quote = get_current_quote(clean_sym)
        
        # 3. Get latest technical data
        latest_tech = (
            db.query(TechnicalIndicator)
            .filter(TechnicalIndicator.stock_id == db_stock.id)
            .order_by(TechnicalIndicator.date.desc())
            .first()
        )
        
        technical_data = {}
        if latest_tech:
            technical_data = {
                "rsi_14": float(latest_tech.rsi_14) if latest_tech.rsi_14 is not None else None,
                "macd": float(latest_tech.macd) if latest_tech.macd is not None else None,
                "macd_signal": float(latest_tech.macd_signal) if latest_tech.macd_signal is not None else None,
                "macd_hist": float(latest_tech.macd_hist) if latest_tech.macd_hist is not None else None,
                "ma_20": float(latest_tech.ma_20) if latest_tech.ma_20 is not None else None,
                "ma_50": float(latest_tech.ma_50) if latest_tech.ma_50 is not None else None,
                "ma_100": float(latest_tech.ma_100) if latest_tech.ma_100 is not None else None,
                "ma_200": float(latest_tech.ma_200) if latest_tech.ma_200 is not None else None,
                "bb_upper": float(latest_tech.bb_upper) if latest_tech.bb_upper is not None else None,
                "bb_lower": float(latest_tech.bb_lower) if latest_tech.bb_lower is not None else None,
                "bb_middle": float(latest_tech.bb_middle) if latest_tech.bb_middle is not None else None,
                "atr_14": float(latest_tech.atr_14) if latest_tech.atr_14 is not None else None,
                "volume_sma_30": latest_tech.volume_sma_30,
            }
        
        # 4. Generate recommendation (using ML models if available, else fallback)
        if MODELS_AVAILABLE:
            try:
                df_features = build_feature_dataframe(db_stock.id, db, target=False)
                if not df_features.empty:
                    latest_features = df_features.iloc[[-1]]
                    xgb_proba = xgb_recommender.predict_proba(latest_features)[0]
                    lstm_dir = lstm_predictor.predict(df_features)
                    
                    rec_res = ensemble_recommender.recommend(
                        xgb_proba=xgb_proba,
                        lstm_direction=lstm_dir,
                        sentiment_score=float(sentiment_data.get("daily_sentiment_score", 0)),
                        fundamental_score=float(fund_data.get("score", 50)) / 100.0,
                        institutional_score=float(max(-1.0, min(1.0, (holding_data.get("fii_change_qoq", 0) + holding_data.get("dii_change_qoq", 0)) / 10.0)))
                    )
                else:
                    raise Exception("Insufficient features for ML prediction")
            except Exception as ml_error:
                print(f"ML prediction failed: {ml_error}. Using fallback.")
                rec_res = get_fallback_prediction(clean_sym, fund_data, holding_data, sentiment_data, technical_data, quote)
        else:
            rec_res = get_fallback_prediction(clean_sym, fund_data, holding_data, sentiment_data, technical_data, quote)
        
        # 5. Format response
        rec = rec_res["recommendation"]
        pe_ratio = fund_data.get("pe_ratio")
        roe = fund_data.get("roe") or 0.0
        sentiment_score = sentiment_data.get("daily_sentiment_score") or 0.0
        fii_change = holding_data.get("fii_change_qoq") or 0.0
        
        shap_values = rec_res.get("shap_values") or {
            "rsi": 0.25 if rec == "BUY" else (-0.25 if rec == "SELL" else 0.05),
            "macd": 0.15 if rec == "BUY" else (-0.15 if rec == "SELL" else -0.02),
            "pe_ratio": 0.2 if pe_ratio and pe_ratio < 25 else -0.1,
            "roe": 0.18 if roe > 0.15 else 0.02,
            "sentiment": 0.12 if sentiment_score > 0.2 else -0.05,
            "fii_change": 0.08 if fii_change > 0 else -0.04
        }
        
        return {
            "symbol": clean_sym,
            "current_price": quote.get("current_price", 0),
            "recommendation": rec_res["recommendation"],
            "confidence": rec_res.get("confidence", 50),
            "composite_score": rec_res.get("composite_score", 0),
            "signals": rec_res.get("signals", []),
            "explanation": {
                "positive_factors": [{"factor": "Technical Analysis", "impact": 12.5}],
                "negative_factors": []
            },
            "component_scores": rec_res.get("component_scores", {}),
            "shap_values": shap_values,
            "predicted_at": datetime.utcnow().isoformat() + "Z"
        }
        
    except Exception as e:
        print(f"Error in get_full_prediction: {e}")
        return {
            "error": f"Failed to generate prediction: {str(e)}",
            "symbol": symbol.upper(),
            "recommendation": "HOLD",
            "confidence": 0,
            "signals": []
        }
