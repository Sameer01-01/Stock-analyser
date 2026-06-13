from datetime import date, datetime
from pydantic import BaseModel, EmailStr, Field
from typing import List, Dict, Any, Optional
from uuid import UUID

# --- AUTH SCHEMAS ---

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: UUID
    email: EmailStr
    full_name: Optional[str] = None
    is_active: bool
    is_premium: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    refresh_token: str

class TokenData(BaseModel):
    email: Optional[str] = None


# --- STOCK SCHEMAS ---

class StockBase(BaseModel):
    symbol: str
    name: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    exchange: str = "NSE"
    isin: Optional[str] = None
    market_cap: Optional[int] = None

class StockCreate(StockBase):
    pass

class StockOut(StockBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# --- PRICE SCHEMAS ---

class PriceOut(BaseModel):
    date: date
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    close: Optional[float] = None
    adj_close: Optional[float] = None
    volume: Optional[int] = None

    class Config:
        from_attributes = True


# --- TECHNICAL SCHEMAS ---

class TechnicalIndicatorOut(BaseModel):
    date: date
    rsi_14: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_hist: Optional[float] = None
    ma_20: Optional[float] = None
    ma_50: Optional[float] = None
    ma_100: Optional[float] = None
    ma_200: Optional[float] = None
    bb_upper: Optional[float] = None
    bb_lower: Optional[float] = None
    bb_middle: Optional[float] = None
    atr_14: Optional[float] = None
    volume_sma_30: Optional[int] = None

    class Config:
        from_attributes = True


# --- FUNDAMENTAL SCHEMAS ---

class FundamentalOut(BaseModel):
    report_date: date
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    ev_ebitda: Optional[float] = None
    dividend_yield: Optional[float] = None
    roe: Optional[float] = None
    roce: Optional[float] = None
    net_profit_margin: Optional[float] = None
    eps: Optional[float] = None
    revenue_growth: Optional[float] = None
    profit_growth: Optional[float] = None
    debt_to_equity: Optional[float] = None

    class Config:
        from_attributes = True


# --- HOLDINGS SCHEMAS ---

class InstitutionalHoldingOut(BaseModel):
    quarter_date: date
    promoter_pct: Optional[float] = None
    fii_pct: Optional[float] = None
    dii_pct: Optional[float] = None
    mutual_fund_pct: Optional[float] = None
    retail_pct: Optional[float] = None

    class Config:
        from_attributes = True


# --- NEWS SCHEMAS ---

class NewsOut(BaseModel):
    id: int
    headline: str
    content: Optional[str] = None
    source: Optional[str] = None
    url: Optional[str] = None
    published_at: Optional[datetime] = None
    sentiment: Optional[str] = None
    sentiment_score: Optional[float] = None

    class Config:
        from_attributes = True


# --- SIGNAL SCHEMAS ---

class SignalOut(BaseModel):
    id: int
    signal_date: date
    signal_type: str
    signal_value: Optional[float] = None
    description: Optional[str] = None
    is_bullish: bool

    class Config:
        from_attributes = True


# --- PREDICTION SCHEMAS ---

class PredictionOut(BaseModel):
    prediction_date: Optional[date] = None
    recommendation: str
    confidence: Optional[float] = None
    xgb_score: Optional[float] = None
    lstm_direction: Optional[str] = None
    sentiment_score: Optional[float] = None
    shap_values: Optional[Dict[str, Any]] = None
    model_version: Optional[str] = None

    class Config:
        from_attributes = True


# --- WATCHLIST SCHEMAS ---

class WatchlistCreate(BaseModel):
    symbol: str
    notes: Optional[str] = None

class WatchlistOut(BaseModel):
    id: int
    stock: StockOut
    added_at: datetime
    notes: Optional[str] = None

    class Config:
        from_attributes = True
