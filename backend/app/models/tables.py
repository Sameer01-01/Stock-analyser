import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Boolean,
    DateTime,
    Integer,
    BigInteger,
    Numeric,
    Date,
    ForeignKey,
    Text,
    UniqueConstraint,
    JSON,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.models.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    is_premium = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    watchlist_items = relationship("Watchlist", back_populates="user", cascade="all, delete-orphan")


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), unique=True, nullable=False)
    name = Column(String(255), nullable=True)
    sector = Column(String(100), nullable=True)
    industry = Column(String(100), nullable=True)
    exchange = Column(String(20), default="NSE")
    isin = Column(String(20), nullable=True)
    market_cap = Column(BigInteger, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    prices = relationship("Price", back_populates="stock", cascade="all, delete-orphan")
    technicals = relationship("TechnicalIndicator", back_populates="stock", cascade="all, delete-orphan")
    fundamentals = relationship("Fundamental", back_populates="stock", cascade="all, delete-orphan")
    holdings = relationship("InstitutionalHolding", back_populates="stock", cascade="all, delete-orphan")
    news = relationship("News", back_populates="stock", cascade="all, delete-orphan")
    predictions = relationship("Prediction", back_populates="stock", cascade="all, delete-orphan")
    signals = relationship("Signal", back_populates="stock", cascade="all, delete-orphan")
    watchlist_users = relationship("Watchlist", back_populates="stock", cascade="all, delete-orphan")


class Price(Base):
    __tablename__ = "prices"

    id = Column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False)
    open = Column(Numeric(12, 2), nullable=True)
    high = Column(Numeric(12, 2), nullable=True)
    low = Column(Numeric(12, 2), nullable=True)
    close = Column(Numeric(12, 2), nullable=True)
    adj_close = Column(Numeric(12, 2), nullable=True)
    volume = Column(BigInteger, nullable=True)

    stock = relationship("Stock", back_populates="prices")

    __table_args__ = (
        UniqueConstraint("stock_id", "date", name="uix_stock_date_prices"),
    )


class TechnicalIndicator(Base):
    __tablename__ = "technical_indicators"

    id = Column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False)
    rsi_14 = Column(Numeric(8, 4), nullable=True)
    macd = Column(Numeric(10, 4), nullable=True)
    macd_signal = Column(Numeric(10, 4), nullable=True)
    macd_hist = Column(Numeric(10, 4), nullable=True)
    ma_20 = Column(Numeric(12, 2), nullable=True)
    ma_50 = Column(Numeric(12, 2), nullable=True)
    ma_100 = Column(Numeric(12, 2), nullable=True)
    ma_200 = Column(Numeric(12, 2), nullable=True)
    bb_upper = Column(Numeric(12, 2), nullable=True)
    bb_lower = Column(Numeric(12, 2), nullable=True)
    bb_middle = Column(Numeric(12, 2), nullable=True)
    atr_14 = Column(Numeric(10, 4), nullable=True)
    volume_sma_30 = Column(BigInteger, nullable=True)

    stock = relationship("Stock", back_populates="technicals")

    __table_args__ = (
        UniqueConstraint("stock_id", "date", name="uix_stock_date_technicals"),
    )


class Fundamental(Base):
    __tablename__ = "fundamentals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    report_date = Column(Date, nullable=False)
    pe_ratio = Column(Numeric(10, 2), nullable=True)
    pb_ratio = Column(Numeric(10, 2), nullable=True)
    ev_ebitda = Column(Numeric(10, 2), nullable=True)
    dividend_yield = Column(Numeric(8, 4), nullable=True)
    roe = Column(Numeric(8, 4), nullable=True)
    roce = Column(Numeric(8, 4), nullable=True)
    net_profit_margin = Column(Numeric(8, 4), nullable=True)
    eps = Column(Numeric(10, 2), nullable=True)
    revenue_growth = Column(Numeric(8, 4), nullable=True)
    profit_growth = Column(Numeric(8, 4), nullable=True)
    debt_to_equity = Column(Numeric(10, 4), nullable=True)

    stock = relationship("Stock", back_populates="fundamentals")

    __table_args__ = (
        UniqueConstraint("stock_id", "report_date", name="uix_stock_report_date_fundamentals"),
    )


class InstitutionalHolding(Base):
    __tablename__ = "institutional_holdings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    quarter_date = Column(Date, nullable=False)
    promoter_pct = Column(Numeric(6, 2), nullable=True)
    fii_pct = Column(Numeric(6, 2), nullable=True)
    dii_pct = Column(Numeric(6, 2), nullable=True)
    mutual_fund_pct = Column(Numeric(6, 2), nullable=True)
    retail_pct = Column(Numeric(6, 2), nullable=True)

    stock = relationship("Stock", back_populates="holdings")

    __table_args__ = (
        UniqueConstraint("stock_id", "quarter_date", name="uix_stock_quarter_date_holdings"),
    )


class News(Base):
    __tablename__ = "news"

    id = Column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=True)
    headline = Column(Text, nullable=False)
    content = Column(Text, nullable=True)
    source = Column(String(100), nullable=True)
    url = Column(Text, nullable=True)
    published_at = Column(DateTime, nullable=True)
    sentiment = Column(String(20), nullable=True)
    sentiment_score = Column(Numeric(5, 4), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    stock = relationship("Stock", back_populates="news")


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    predicted_at = Column(DateTime, default=datetime.utcnow)
    prediction_date = Column(Date, nullable=True)
    recommendation = Column(String(10), nullable=False)  # BUY, HOLD, SELL
    confidence = Column(Numeric(5, 2), nullable=True)
    xgb_score = Column(Numeric(5, 4), nullable=True)
    lstm_direction = Column(String(10), nullable=True)  # UP, DOWN
    sentiment_score = Column(Numeric(5, 4), nullable=True)
    shap_values = Column(JSONB().with_variant(JSON, "sqlite"), nullable=True)
    model_version = Column(String(50), nullable=True)

    stock = relationship("Stock", back_populates="predictions")


class Watchlist(Base):
    __tablename__ = "watchlists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    added_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)

    user = relationship("User", back_populates="watchlist_items")
    stock = relationship("Stock", back_populates="watchlist_users")

    __table_args__ = (
        UniqueConstraint("user_id", "stock_id", name="uix_user_stock_watchlist"),
    )


class Signal(Base):
    __tablename__ = "signals"

    id = Column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    signal_date = Column(Date, nullable=False)
    signal_type = Column(String(20), nullable=False)  # RSI_OVERSOLD, MACD_CROSSOVER, etc.
    signal_value = Column(Numeric(12, 4), nullable=True)
    description = Column(Text, nullable=True)
    is_bullish = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    stock = relationship("Stock", back_populates="signals")
