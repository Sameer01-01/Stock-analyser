from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.models.database import get_db
from app.services import (
    stock_service,
    technical_service,
    fundamental_service,
    holdings_service,
    news_service,
    prediction_service
)
from app.schemas import schemas
from app.models.tables import Price, TechnicalIndicator, Fundamental, InstitutionalHolding, News, Signal
from app.services.mock_data_service import (
    generate_price_history, generate_technical_indicators, generate_fundamentals,
    generate_holdings, generate_news, generate_prediction, generate_shap_values, MOCK_STOCKS
)

router = APIRouter()

@router.get("/{symbol}")
def get_stock(symbol: str, db: Session = Depends(get_db)):
    resolved_sym = stock_service.resolve_symbol(symbol)
    if not resolved_sym:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' is not listed on NSE.")
    clean_sym = resolved_sym
    # Ingest stock metadata
    stock_meta = stock_service.fetch_stock_data(clean_sym, db)
    # Get quote
    quote = stock_service.get_current_quote(clean_sym)
    return {
        **quote,
        "symbol": clean_sym,
        "sector": stock_meta.get("sector", "Technology"),
        "industry": stock_meta.get("industry", "Software Services")
    }


@router.get("/{symbol}/history")
def get_stock_history(symbol: str, period: str = "1y", db: Session = Depends(get_db)):
    resolved_sym = stock_service.resolve_symbol(symbol)
    if not resolved_sym:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' is not listed on NSE.")
    clean_sym = resolved_sym
    return stock_service.get_historical_prices(clean_sym, period, db)


@router.get("/{symbol}/technical")
def get_stock_technical(symbol: str, db: Session = Depends(get_db)):
    resolved_sym = stock_service.resolve_symbol(symbol)
    if not resolved_sym:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' is not listed on NSE.")
    clean_sym = resolved_sym
    tech_data = technical_service.calculate_technicals(clean_sym, db)
    if tech_data:
        # Map aliases for frontend compatibility
        tech_data["rsi"] = tech_data.get("rsi_14")
        tech_data["signal"] = tech_data.get("macd_signal")
        tech_data["histogram"] = tech_data.get("macd_hist")
        tech_data["sma_20"] = tech_data.get("ma_20")
        tech_data["sma_50"] = tech_data.get("ma_50")
        tech_data["sma_200"] = tech_data.get("ma_200")
        tech_data["bollinger_upper"] = tech_data.get("bb_upper")
        tech_data["bollinger_lower"] = tech_data.get("bb_lower")
        tech_data["bollinger_middle"] = tech_data.get("bb_middle")
    return tech_data


@router.get("/{symbol}/fundamentals")
def get_stock_fundamentals(symbol: str, db: Session = Depends(get_db)):
    resolved_sym = stock_service.resolve_symbol(symbol)
    if not resolved_sym:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' is not listed on NSE.")
    clean_sym = resolved_sym
    return fundamental_service.fetch_fundamentals(clean_sym, db)


@router.get("/{symbol}/holdings")
def get_stock_holdings(symbol: str, db: Session = Depends(get_db)):
    resolved_sym = stock_service.resolve_symbol(symbol)
    if not resolved_sym:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' is not listed on NSE.")
    clean_sym = resolved_sym
    return holdings_service.fetch_holdings(clean_sym, db)


@router.get("/{symbol}/news")
def get_stock_news(symbol: str, db: Session = Depends(get_db)):
    resolved_sym = stock_service.resolve_symbol(symbol)
    if not resolved_sym:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' is not listed on NSE.")
    clean_sym = resolved_sym
    db_stock = stock_service.get_db_stock(db, clean_sym)
    news_items = news_service.fetch_news(clean_sym, db_stock.name or clean_sym, db)
    
    result = []
    for n in news_items:
        result.append({
            "id": n.id,
            "headline": n.headline,
            "title": n.headline, # alias
            "content": n.content,
            "source": n.source,
            "url": n.url,
            "link": n.url, # alias
            "published_at": n.published_at.isoformat() if n.published_at else None,
            "date": n.published_at.isoformat() if n.published_at else None, # alias
            "sentiment": n.sentiment,
            "sentiment_score": float(n.sentiment_score) if n.sentiment_score is not None else 0.0
        })
    return result


@router.get("/{symbol}/signals")
def get_stock_signals(symbol: str, db: Session = Depends(get_db)):
    resolved_sym = stock_service.resolve_symbol(symbol)
    if not resolved_sym:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' is not listed on NSE.")
    clean_sym = resolved_sym
    db_stock = stock_service.get_db_stock(db, clean_sym)
    signals = db.query(Signal).filter(Signal.stock_id == db_stock.id).order_by(Signal.signal_date.desc()).all()
    return [
        {
            "id": sig.id,
            "signal_date": sig.signal_date.isoformat(),
            "signal_type": sig.signal_type,
            "signal_value": float(sig.signal_value) if sig.signal_value else None,
            "description": sig.description,
            "is_bullish": sig.is_bullish
        }
        for sig in signals
    ]


@router.get("/{symbol}/prediction")
def get_stock_prediction(symbol: str, db: Session = Depends(get_db)):
    resolved_sym = stock_service.resolve_symbol(symbol)
    if not resolved_sym:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' is not listed on NSE.")
    clean_sym = resolved_sym
    return prediction_service.get_full_prediction(clean_sym, db)
