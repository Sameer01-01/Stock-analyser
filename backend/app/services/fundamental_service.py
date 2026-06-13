import yfinance as yf
import pandas as pd
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.models.tables import Fundamental
from app.services.stock_service import get_db_stock, clean_symbol

def fetch_fundamentals(symbol: str, db: Session) -> dict:
    db_stock = get_db_stock(db, symbol)
    yf_symbol = clean_symbol(symbol)
    
    ticker = yf.Ticker(yf_symbol)
    info = {}
    try:
        info = ticker.info or {}
    except Exception:
        pass
    
    # Extract fundamental metrics from info
    pe = info.get("trailingPE", None)
    pb = info.get("priceToBook", None)
    ev_ebitda = info.get("enterpriseToEbitda", None)
    div_yield = info.get("dividendYield", None)
    roe = info.get("returnOnEquity", None)
    roce = info.get("returnOnCapitalEmployed", None) # might not exist directly, fallback to ROE or calculate
    net_margin = info.get("profitMargins", None)
    eps = info.get("trailingEps", None)
    rev_growth = info.get("revenueGrowth", None)
    prof_growth = info.get("earningsGrowth", None)
    de = info.get("debtToEquity", None)
    
    # Convert D/E from percentage to decimal ratio if it's > 10 (e.g. 80.5% represented as 80.5 in yahoo info)
    if de is not None and de > 2.0:
        de = de / 100.0
        
    # Standardize ROE (e.g., 0.15 is 15%)
    # Some tickers report ROE as 0.18, some report as 18.0. Standardize to decimal.
    if roe is not None and roe > 1.0:
         roe = roe / 100.0
    if roce is not None and roce > 1.0:
         roce = roce / 100.0
    if rev_growth is not None and rev_growth > 1.0:
         rev_growth = rev_growth / 100.0
    if prof_growth is not None and prof_growth > 1.0:
         prof_growth = prof_growth / 100.0
    if net_margin is not None and net_margin > 1.0:
         net_margin = net_margin / 100.0
         
    # ROCE fallback
    if roce is None and roe is not None:
        roce = roe * 1.1 # standard approximation if unavailable
        
    report_date = date.today() # Daily run or latest available date
    
    # Store in DB
    fundamental_data = {
        "stock_id": db_stock.id,
        "report_date": report_date,
        "pe_ratio": float(pe) if pe is not None else None,
        "pb_ratio": float(pb) if pb is not None else None,
        "ev_ebitda": float(ev_ebitda) if ev_ebitda is not None else None,
        "dividend_yield": float(div_yield) if div_yield is not None else None,
        "roe": float(roe) if roe is not None else None,
        "roce": float(roce) if roce is not None else None,
        "net_profit_margin": float(net_margin) if net_margin is not None else None,
        "eps": float(eps) if eps is not None else None,
        "revenue_growth": float(rev_growth) if rev_growth is not None else None,
        "profit_growth": float(prof_growth) if prof_growth is not None else None,
        "debt_to_equity": float(de) if de is not None else None,
    }
    
    stmt = insert(Fundamental).values(fundamental_data)
    stmt = stmt.on_conflict_do_update(
        index_elements=["stock_id", "report_date"],
        set_={
            "pe_ratio": stmt.excluded.pe_ratio,
            "pb_ratio": stmt.excluded.pb_ratio,
            "ev_ebitda": stmt.excluded.ev_ebitda,
            "dividend_yield": stmt.excluded.dividend_yield,
            "roe": stmt.excluded.roe,
            "roce": stmt.excluded.roce,
            "net_profit_margin": stmt.excluded.net_profit_margin,
            "eps": stmt.excluded.eps,
            "revenue_growth": stmt.excluded.revenue_growth,
            "profit_growth": stmt.excluded.profit_growth,
            "debt_to_equity": stmt.excluded.debt_to_equity,
        }
    )
    db.execute(stmt)
    db.commit()
    
    # Score metrics
    score_breakdown = score_fundamentals(fundamental_data)
    fundamental_data["score"] = score_breakdown["total_score"]
    fundamental_data["score_breakdown"] = score_breakdown
    
    return fundamental_data

def score_fundamentals(metrics: dict) -> dict:
    pe = metrics.get("pe_ratio")
    roe = metrics.get("roe")
    rev_growth = metrics.get("revenue_growth")
    prof_growth = metrics.get("profit_growth")
    de = metrics.get("debt_to_equity")
    div_yield = metrics.get("dividend_yield")
    
    pe_pts = 0
    roe_pts = 0
    rev_pts = 0
    prof_pts = 0
    de_pts = 0
    div_pts = 0
    
    # PE Ratio (Max 15)
    if pe is not None:
        if 0 < pe < 25:
            pe_pts = 15
        elif 25 <= pe < 40:
            pe_pts = 8
            
    # ROE (Max 20)
    if roe is not None:
        if roe >= 0.15:
            roe_pts = 20
        elif roe >= 0.10:
            roe_pts = 10
            
    # Revenue Growth (Max 20)
    if rev_growth is not None:
        if rev_growth >= 0.10:
            rev_pts = 20
        elif rev_growth >= 0.05:
            rev_pts = 10
            
    # Profit Growth (Max 15)
    if prof_growth is not None:
        if prof_growth >= 0.10:
            prof_pts = 15
        elif prof_growth >= 0.05:
            prof_pts = 8
            
    # Debt to Equity (Max 15)
    if de is not None:
        if de <= 1.0:
            de_pts = 15
        elif de <= 2.0:
            de_pts = 7
    else:
        # Default points if debt-free or no data (e.g. IT sector has low/no debt)
        de_pts = 10
        
    # Dividend Yield (Max 15)
    if div_yield is not None:
        if div_yield >= 0.01:
            div_pts = 15
        elif div_yield > 0:
            div_pts = 8
            
    total_score = pe_pts + roe_pts + rev_pts + prof_pts + de_pts + div_pts
    
    return {
        "pe_points": pe_pts,
        "roe_points": roe_pts,
        "revenue_growth_points": rev_pts,
        "profit_growth_points": prof_pts,
        "debt_to_equity_points": de_pts,
        "dividend_yield_points": div_pts,
        "total_score": total_score
    }
