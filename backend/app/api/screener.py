from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Dict, Any

from app.models.database import get_db
from app.models.tables import Stock, Fundamental, Prediction
from app.services.stock_service import get_current_quote

router = APIRouter()

@router.get("/")
def screen_stocks(
    pe_max: float = Query(None),
    roe_min: float = Query(None),
    revenue_growth_min: float = Query(None),
    market_cap_min: float = Query(None),
    sector: str = Query(None),
    recommendation: str = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Stock)
    
    # Filter by sector
    if sector:
        query = query.filter(Stock.sector.ilike(f"%{sector}%"))
        
    # Filter by market cap
    if market_cap_min is not None:
        query = query.filter(Stock.market_cap >= market_cap_min)
        
    stocks = query.all()
    results = []
    
    for stock in stocks:
        # Get latest fundamentals
        latest_fund = (
            db.query(Fundamental)
            .filter(Fundamental.stock_id == stock.id)
            .order_by(Fundamental.report_date.desc())
            .first()
        )
        
        # Get latest predictions
        latest_pred = (
            db.query(Prediction)
            .filter(Prediction.stock_id == stock.id)
            .order_by(Prediction.predicted_at.desc())
            .first()
        )
        
        # Apply PE filters
        if pe_max is not None:
            if not latest_fund or latest_fund.pe_ratio is None or latest_fund.pe_ratio > pe_max:
                continue
                
        # Apply ROE filters
        if roe_min is not None:
            if not latest_fund or latest_fund.roe is None or latest_fund.roe < roe_min / 100.0:
                continue
                
        # Apply Revenue Growth filters
        if revenue_growth_min is not None:
            if not latest_fund or latest_fund.revenue_growth is None or latest_fund.revenue_growth < revenue_growth_min / 100.0:
                continue
                
        # Apply recommendation filters
        if recommendation:
            if not latest_pred or latest_pred.recommendation.upper() != recommendation.upper():
                continue
                
        # Fetch current quote
        try:
            quote = get_current_quote(stock.symbol)
        except Exception:
            quote = {}
            
        results.append({
            "id": stock.id,
            "symbol": stock.symbol,
            "name": stock.name,
            "sector": stock.sector,
            "market_cap": stock.market_cap,
            "price": quote.get("current_price"),
            "change_pct": quote.get("change_pct", 0.0),
            "pe_ratio": float(latest_fund.pe_ratio) if latest_fund and latest_fund.pe_ratio else None,
            "roe": float(latest_fund.roe) * 100.0 if latest_fund and latest_fund.roe else None,
            "revenue_growth": float(latest_fund.revenue_growth) * 100.0 if latest_fund and latest_fund.revenue_growth else None,
            "recommendation": latest_pred.recommendation if latest_pred else "N/A",
            "confidence": float(latest_pred.confidence) if latest_pred and latest_pred.confidence else None,
        })
        
    return results
