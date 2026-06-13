import os
import json
import redis
import httpx
import pandas as pd
import yfinance as yf
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError

from app.models.tables import Stock, Price, TechnicalIndicator
from app.models.database import SessionLocal

# Connect to Redis with fallback
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
r_client = None

try:
    r_client = redis.from_url(redis_url, decode_responses=True, socket_connect_timeout=2)
    r_client.ping()  # Test connection
except Exception as e:
    print(f"Warning: Redis connection failed: {e}. Operating without cache.")
    r_client = None  # Fallback to no caching

def clean_symbol(symbol: str) -> str:
    symbol = symbol.upper().strip()
    if not symbol.endswith(".NS") and "^" not in symbol:
        return f"{symbol}.NS"
    return symbol

ALIAS_MAP = {
    "SBI": "SBIN",
    "STATE BANK": "SBIN",
    "STATE BANK OF INDIA": "SBIN",
    "RELIANCE": "RELIANCE",
    "RELIANCE INDUSTRIES": "RELIANCE",
    "TCS": "TCS",
    "TATA CONSULTANCY": "TCS",
    "TATA CONSULTANCY SERVICES": "TCS",
    "HDFC": "HDFCBANK",
    "HDFC BANK": "HDFCBANK",
    "INFOSYS": "INFY",
    "ICICI": "ICICIBANK",
    "ICICI BANK": "ICICIBANK",
    "WIPRO": "WIPRO",
    "ZOMATO": "ZOMATO",
    "ITC": "ITC",
    "MARUTI": "MARUTI",
    "MARUTI SUZUKI": "MARUTI",
    "TATA MOTORS": "TATAMOTORS",
    "BHARTI AIRTEL": "BHARTIARTL",
    "AIRTEL": "BHARTIARTL",
    "KOTAK": "KOTAKBANK",
    "KOTAK MAHINDRA": "KOTAKBANK",
    "AXIS": "AXISBANK",
    "AXIS BANK": "AXISBANK",
    "LT": "LT",
    "LARSEN": "LT",
    "LARSEN AND TOUBRO": "LT",
    "LARSEN & TOUBRO": "LT",
    "ASIAN PAINTS": "ASIANPAINT",
    "HCL TECH": "HCLTECH",
    "HCL TECHNOLOGIES": "HCLTECH",
}

RESOLVED_CACHE = {}

def resolve_symbol(symbol: str) -> str | None:
    query = symbol.upper().strip().replace(".NS", "")
    
    # 1. Check direct match in ALIAS_MAP
    if query in ALIAS_MAP:
        return ALIAS_MAP[query]
        
    # 2. Check cache
    if query in RESOLVED_CACHE:
        return RESOLVED_CACHE[query]
        
    # 3. Check if query itself is a valid NSE symbol directly
    try:
        ticker = yf.Ticker(f"{query}.NS")
        if ticker.fast_info and ticker.fast_info.get("lastPrice") is not None:
            RESOLVED_CACHE[query] = query
            return query
    except Exception:
        pass
        
    # 4. Query Yahoo Finance Search API
    url = f"https://query2.finance.yahoo.com/v1/finance/search?q={query}&quotesCount=10"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        resp = httpx.get(url, headers=headers, timeout=5.0)
        if resp.status_code == 200:
            quotes = resp.json().get("quotes", [])
            for q in quotes:
                sym = q.get("symbol", "")
                exch = q.get("exchange", "")
                # Match Indian exchanges or .NS / .BO symbols
                if exch in ["NSE", "BSE", "NSI"] or sym.endswith(".NS") or sym.endswith(".BO"):
                    clean = sym.split(".")[0].upper()
                    # Verify if this symbol works on NSE
                    try:
                        t = yf.Ticker(f"{clean}.NS")
                        if t.fast_info and t.fast_info.get("lastPrice") is not None:
                            RESOLVED_CACHE[query] = clean
                            return clean
                    except Exception:
                        pass
    except Exception as e:
        print(f"Error in resolve_symbol search: {e}")
        
    return None

def get_db_stock(db: Session, symbol: str) -> Stock:
    # Look up by cleaned symbol
    clean_sym = symbol.replace(".NS", "").upper().strip()
    stock = db.query(Stock).filter(Stock.symbol == clean_sym).first()
    if not stock:
        # Create stock placeholder
        stock = Stock(symbol=clean_sym, name=clean_sym, exchange="NSE")
        try:
            db.add(stock)
            db.commit()
            db.refresh(stock)
        except IntegrityError:
            db.rollback()
            # Try loading it again, it should have been inserted by the competing transaction
            stock = db.query(Stock).filter(Stock.symbol == clean_sym).first()
    return stock

def fetch_stock_data(symbol: str, db: Session = None) -> dict:
    created_session = False
    if db is None:
        db = SessionLocal()
        created_session = True
        
    try:
        clean_sym = symbol.replace(".NS", "").upper().strip()
        yf_symbol = clean_symbol(symbol)
        
        # Check cache
        cache_key = f"stock_data:{clean_sym}"
        if r_client:
            cached = r_client.get(cache_key)
            if cached:
                return json.loads(cached)
            
        ticker = yf.Ticker(yf_symbol)
        info = {}
        try:
            info = ticker.info or {}
        except Exception:
            pass
        
        # Get or create stock record
        db_stock = get_db_stock(db, clean_sym)
        
        # Update metadata
        db_stock.name = info.get("longName", info.get("shortName", db_stock.name)) if info else db_stock.name
        db_stock.sector = info.get("sector", db_stock.sector) if info else db_stock.sector
        db_stock.industry = info.get("industry", db_stock.industry) if info else db_stock.industry
        db_stock.market_cap = info.get("marketCap", db_stock.market_cap) if info else db_stock.market_cap
        db_stock.isin = info.get("isin", db_stock.isin) if info else db_stock.isin
        db.commit()
        
        # Fetch 5 years history
        hist = ticker.history(period="5y")
        if not hist.empty:
            prices_to_insert = []
            for timestamp, row in hist.iterrows():
                # We save date only
                dt = timestamp.date()
                prices_to_insert.append({
                    "stock_id": db_stock.id,
                    "date": dt,
                    "open": float(row["Open"]) if pd.notnull(row["Open"]) else None,
                    "high": float(row["High"]) if pd.notnull(row["High"]) else None,
                    "low": float(row["Low"]) if pd.notnull(row["Low"]) else None,
                    "close": float(row["Close"]) if pd.notnull(row["Close"]) else None,
                    "adj_close": float(row["Close"]) if pd.notnull(row["Close"]) else None,
                    "volume": int(row["Volume"]) if pd.notnull(row["Volume"]) else None,
                })
                
            # Perform bulk upsert for prices
            for chunk in range(0, len(prices_to_insert), 1000):
                sub_chunk = prices_to_insert[chunk:chunk + 1000]
                stmt = insert(Price).values(sub_chunk)
                stmt = stmt.on_conflict_do_update(
                    index_elements=["stock_id", "date"],
                    set_={
                        "open": stmt.excluded.open,
                        "high": stmt.excluded.high,
                        "low": stmt.excluded.low,
                        "close": stmt.excluded.close,
                        "adj_close": stmt.excluded.adj_close,
                        "volume": stmt.excluded.volume,
                    }
                )
                db.execute(stmt)
            db.commit()
            
        result = {
            "id": db_stock.id,
            "symbol": db_stock.symbol,
            "name": db_stock.name,
            "sector": db_stock.sector,
            "industry": db_stock.industry,
            "market_cap": db_stock.market_cap,
            "exchange": db_stock.exchange,
            "isin": db_stock.isin,
        }
        
        # Cache results in Redis for 15 minutes
        if r_client:
            r_client.setex(cache_key, 900, json.dumps(result))
        return result
        
    finally:
        if created_session:
            db.close()

def get_current_quote(symbol: str) -> dict:
    clean_sym = symbol.replace(".NS", "").upper().strip()
    yf_symbol = clean_symbol(symbol)
    
    # Cache key
    cache_key = f"quote:{clean_sym}"
    if r_client:
        cached = r_client.get(cache_key)
        if cached:
            return json.loads(cached)
        
    ticker = yf.Ticker(yf_symbol)
    
    # Try to use fast_info or fallback to info
    current_price = None
    open_price = None
    prev_close = None
    volume = None
    day_high = None
    day_low = None
    year_high = None
    year_low = None
    market_cap = None
    
    try:
        f_info = ticker.fast_info
        current_price = f_info.get("lastPrice", None)
        open_price = f_info.get("open", None)
        prev_close = f_info.get("previousClose", None)
        volume = f_info.get("lastVolume", None)
        day_high = f_info.get("dayHigh", None)
        day_low = f_info.get("dayLow", None)
        year_high = f_info.get("yearHigh", None)
        year_low = f_info.get("yearLow", None)
        market_cap = f_info.get("marketCap", None)
    except Exception:
        pass
        
    if current_price is None:
        try:
            info = ticker.info or {}
            current_price = info.get("currentPrice", info.get("regularMarketPrice", None))
            open_price = info.get("open", info.get("regularMarketOpen", None))
            prev_close = info.get("previousClose", info.get("regularMarketPreviousClose", None))
            volume = info.get("volume", info.get("regularMarketVolume", None))
            day_high = info.get("dayHigh", info.get("regularMarketDayHigh", None))
            day_low = info.get("dayLow", info.get("regularMarketDayLow", None))
            year_high = info.get("fiftyTwoWeekHigh", None)
            year_low = info.get("fiftyTwoWeekLow", None)
            market_cap = info.get("marketCap", None)
        except Exception:
            pass

    # Safe lookup for longName
    long_name = clean_sym
    try:
        info = ticker.info
        if info:
            long_name = info.get("longName", clean_sym)
    except Exception:
        pass

    # Calculate change
    change = 0.0
    change_pct = 0.0
    if current_price and prev_close:
        change = current_price - prev_close
        change_pct = (change / prev_close) * 100
        
    quote = {
        "symbol": clean_sym,
        "name": long_name,
        "current_price": round(current_price, 2) if current_price else None,
        "open": round(open_price, 2) if open_price else None,
        "high": round(day_high, 2) if day_high else None,
        "low": round(day_low, 2) if day_low else None,
        "previous_close": round(prev_close, 2) if prev_close else None,
        "volume": int(volume) if volume else None,
        "52_week_high": round(year_high, 2) if year_high else None,
        "52_week_low": round(year_low, 2) if year_low else None,
        "market_cap": int(market_cap) if market_cap else None,
        "change": round(change, 2),
        "change_pct": round(change_pct, 4)
    }
    
    # Cache for 1 minute
    if r_client:
        r_client.setex(cache_key, 60, json.dumps(quote))
    return quote

def get_historical_prices(symbol: str, period: str = "1y", db: Session = None) -> list:
    created_session = False
    if db is None:
        db = SessionLocal()
        created_session = True
        
    try:
        clean_sym = symbol.replace(".NS", "").upper().strip()
        db_stock = get_db_stock(db, clean_sym)
        
        # Map period to days/start date
        today = date.today()
        if period == "1d":
            start_date = today - timedelta(days=1)
        elif period == "1wk":
            start_date = today - timedelta(weeks=1)
        elif period == "1mo":
            start_date = today - timedelta(days=30)
        elif period == "6mo":
            start_date = today - timedelta(days=180)
        elif period == "1y":
            start_date = today - timedelta(days=365)
        else: # 5y
            start_date = today - timedelta(days=365 * 5)
            
        prices = (
            db.query(Price)
            .filter(Price.stock_id == db_stock.id, Price.date >= start_date)
            .order_by(Price.date.asc())
            .all()
        )
        
        # If no prices found, fetch them
        if not prices:
            fetch_stock_data(clean_sym, db)
            try:
                from app.services.technical_service import calculate_technicals
                calculate_technicals(clean_sym, db)
            except Exception as e:
                print(f"Error calculating technicals: {e}")
            prices = (
                db.query(Price)
                .filter(Price.stock_id == db_stock.id, Price.date >= start_date)
                .order_by(Price.date.asc())
                .all()
            )
            
        # Fetch matching technical indicators
        indicators = (
            db.query(TechnicalIndicator)
            .filter(TechnicalIndicator.stock_id == db_stock.id, TechnicalIndicator.date >= start_date)
            .all()
        )
        
        # Calculate indicators if they exist in prices but not indicators
        if not indicators and prices:
            try:
                from app.services.technical_service import calculate_technicals
                calculate_technicals(clean_sym, db)
                indicators = (
                    db.query(TechnicalIndicator)
                    .filter(TechnicalIndicator.stock_id == db_stock.id, TechnicalIndicator.date >= start_date)
                    .all()
                )
            except Exception as e:
                print(f"Error calculating technicals in get_historical_prices: {e}")
                
        indicators_map = {ind.date: ind for ind in indicators}
            
        return [
            {
                "date": p.date.isoformat(),
                "open": float(p.open) if p.open else None,
                "high": float(p.high) if p.high else None,
                "low": float(p.low) if p.low else None,
                "close": float(p.close) if p.close else None,
                "volume": int(p.volume) if p.volume else None,
                "rsi_14": float(ind.rsi_14) if ind and ind.rsi_14 is not None else None,
                "macd": float(ind.macd) if ind and ind.macd is not None else None,
                "macd_signal": float(ind.macd_signal) if ind and ind.macd_signal is not None else None,
                "macd_hist": float(ind.macd_hist) if ind and ind.macd_hist is not None else None,
                "ma_20": float(ind.ma_20) if ind and ind.ma_20 is not None else None,
                "ma_50": float(ind.ma_50) if ind and ind.ma_50 is not None else None,
                "ma_100": float(ind.ma_100) if ind and ind.ma_100 is not None else None,
                "ma_200": float(ind.ma_200) if ind and ind.ma_200 is not None else None,
                "bb_upper": float(ind.bb_upper) if ind and ind.bb_upper is not None else None,
                "bb_lower": float(ind.bb_lower) if ind and ind.bb_lower is not None else None,
                "bb_middle": float(ind.bb_middle) if ind and ind.bb_middle is not None else None,
            }
            for p in prices
            for ind in [indicators_map.get(p.date)]
        ]
    finally:
        if created_session:
            db.close()
