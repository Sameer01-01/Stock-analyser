import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from app.models.tables import Price, TechnicalIndicator, Fundamental, InstitutionalHolding, News

FEATURE_NAMES = [
    "rsi_14", "macd", "macd_signal", "macd_hist", "ma_20", "ma_50", "ma_100", "ma_200",
    "bb_upper", "bb_lower", "atr_14", "price_vs_ma20", "price_vs_ma50", "price_vs_ma200",
    "volume_ratio", "ma20_vs_ma50", "bb_width", "bb_position", "momentum_5d", "momentum_10d",
    "momentum_20d", "volatility_20d",
    "pe_ratio", "pb_ratio", "roe", "roce", "net_profit_margin", "revenue_growth", "profit_growth",
    "debt_to_equity", "dividend_yield", "eps",
    "daily_sentiment_score", "weekly_sentiment_avg", "news_count_7d", "positive_news_ratio_7d", "sentiment_momentum",
    "promoter_pct", "fii_pct", "dii_pct", "fii_change_qoq", "dii_change_qoq", "promoter_change_qoq"
]

LSTM_FEATURE_NAMES = [
    'close', 'volume', 'rsi_14', 'macd', 'bb_position',
    'volume_ratio', 'momentum_5d', 'atr_14', 
    'daily_sentiment_score', 'fii_change_qoq'
]

def build_feature_dataframe(stock_id: int, db: Session, target: bool = True) -> pd.DataFrame:
    # 1. Fetch historical prices
    prices = db.query(Price).filter(Price.stock_id == stock_id).order_by(Price.date.asc()).all()
    if len(prices) < 30:
        return pd.DataFrame()
        
    df_prices = pd.DataFrame([{
        "date": p.date,
        "open": float(p.open) if p.open else 0.0,
        "high": float(p.high) if p.high else 0.0,
        "low": float(p.low) if p.low else 0.0,
        "close": float(p.close) if p.close else 0.0,
        "volume": float(p.volume) if p.volume else 0.0,
    } for p in prices])
    
    # 2. Fetch technical indicators
    techs = db.query(TechnicalIndicator).filter(TechnicalIndicator.stock_id == stock_id).order_by(TechnicalIndicator.date.asc()).all()
    df_techs = pd.DataFrame([{
        "date": t.date,
        "rsi_14": float(t.rsi_14) if t.rsi_14 is not None else np.nan,
        "macd": float(t.macd) if t.macd is not None else np.nan,
        "macd_signal": float(t.macd_signal) if t.macd_signal is not None else np.nan,
        "macd_hist": float(t.macd_hist) if t.macd_hist is not None else np.nan,
        "ma_20": float(t.ma_20) if t.ma_20 is not None else np.nan,
        "ma_50": float(t.ma_50) if t.ma_50 is not None else np.nan,
        "ma_100": float(t.ma_100) if t.ma_100 is not None else np.nan,
        "ma_200": float(t.ma_200) if t.ma_200 is not None else np.nan,
        "bb_upper": float(t.bb_upper) if t.bb_upper is not None else np.nan,
        "bb_lower": float(t.bb_lower) if t.bb_lower is not None else np.nan,
        "bb_middle": float(t.bb_middle) if t.bb_middle is not None else np.nan,
        "atr_14": float(t.atr_14) if t.atr_14 is not None else np.nan,
        "volume_sma_30": float(t.volume_sma_30) if t.volume_sma_30 is not None else np.nan,
    } for t in techs])
    
    # Merge price and technicals
    if df_techs.empty:
        # If no indicators are in DB, create empty columns
        for col in ["rsi_14", "macd", "macd_signal", "macd_hist", "ma_20", "ma_50", "ma_100", "ma_200", "bb_upper", "bb_lower", "bb_middle", "atr_14", "volume_sma_30"]:
            df_prices[col] = np.nan
        df_merged = df_prices
    else:
        df_merged = pd.merge(df_prices, df_techs, on="date", how="left")

    # 3. Add custom engineered technical features
    close = df_merged["close"]
    df_merged["price_vs_ma20"] = close / df_merged["ma_20"] - 1.0
    df_merged["price_vs_ma50"] = close / df_merged["ma_50"] - 1.0
    df_merged["price_vs_ma200"] = close / df_merged["ma_200"] - 1.0
    df_merged["volume_ratio"] = df_merged["volume"] / df_merged["volume_sma_30"]
    df_merged["ma20_vs_ma50"] = df_merged["ma_20"] / df_merged["ma_50"] - 1.0
    df_merged["bb_width"] = (df_merged["bb_upper"] - df_merged["bb_lower"]) / df_merged["bb_middle"]
    df_merged["bb_position"] = (close - df_merged["bb_lower"]) / (df_merged["bb_upper"] - df_merged["bb_lower"] + 1e-8)
    df_merged["momentum_5d"] = close / close.shift(5) - 1.0
    df_merged["momentum_10d"] = close / close.shift(10) - 1.0
    df_merged["momentum_20d"] = close / close.shift(20) - 1.0
    
    # Volatility
    returns = close.pct_change()
    df_merged["volatility_20d"] = returns.rolling(20).std()

    # 4. Fetch fundamentals (join quarterly/last available to dates)
    funds = db.query(Fundamental).filter(Fundamental.stock_id == stock_id).order_by(Fundamental.report_date.asc()).all()
    if funds:
        df_funds = pd.DataFrame([{
            "date": f.report_date,
            "pe_ratio": float(f.pe_ratio) if f.pe_ratio is not None else np.nan,
            "pb_ratio": float(f.pb_ratio) if f.pb_ratio is not None else np.nan,
            "ev_ebitda": float(f.ev_ebitda) if f.ev_ebitda is not None else np.nan,
            "dividend_yield": float(f.dividend_yield) if f.dividend_yield is not None else np.nan,
            "roe": float(f.roe) if f.roe is not None else np.nan,
            "roce": float(f.roce) if f.roce is not None else np.nan,
            "net_profit_margin": float(f.net_profit_margin) if f.net_profit_margin is not None else np.nan,
            "eps": float(f.eps) if f.eps is not None else np.nan,
            "revenue_growth": float(f.revenue_growth) if f.revenue_growth is not None else np.nan,
            "profit_growth": float(f.profit_growth) if f.profit_growth is not None else np.nan,
            "debt_to_equity": float(f.debt_to_equity) if f.debt_to_equity is not None else np.nan,
        } for f in funds])
        # Merge on date, and forward fill since fundamentals change quarterly
        df_merged["date_dt"] = pd.to_datetime(df_merged["date"])
        df_funds["date_dt"] = pd.to_datetime(df_funds["date"])
        df_funds = df_funds.drop(columns=["date"])
        
        df_merged = pd.merge_asof(df_merged.sort_values("date_dt"), df_funds.sort_values("date_dt"), on="date_dt", direction="backward")
        df_merged = df_merged.drop(columns=["date_dt"])
    else:
        # Pad with NaNs
        for col in ["pe_ratio", "pb_ratio", "ev_ebitda", "dividend_yield", "roe", "roce", "net_profit_margin", "revenue_growth", "profit_growth", "debt_to_equity", "eps"]:
            df_merged[col] = np.nan

    # 5. Fetch institutional holdings
    holdings = db.query(InstitutionalHolding).filter(InstitutionalHolding.stock_id == stock_id).order_by(InstitutionalHolding.quarter_date.asc()).all()
    if holdings:
        df_holdings = pd.DataFrame([{
            "date": h.quarter_date,
            "promoter_pct": float(h.promoter_pct) if h.promoter_pct is not None else np.nan,
            "fii_pct": float(h.fii_pct) if h.fii_pct is not None else np.nan,
            "dii_pct": float(h.dii_pct) if h.dii_pct is not None else np.nan,
            "mutual_fund_pct": float(h.mutual_fund_pct) if h.mutual_fund_pct is not None else np.nan,
            "retail_pct": float(h.retail_pct) if h.retail_pct is not None else np.nan,
        } for h in holdings])
        
        # Calculate QoQ changes
        df_holdings["fii_change_qoq"] = df_holdings["fii_pct"].diff()
        df_holdings["dii_change_qoq"] = df_holdings["dii_pct"].diff()
        df_holdings["promoter_change_qoq"] = df_holdings["promoter_pct"].diff()
        
        df_merged["date_dt"] = pd.to_datetime(df_merged["date"])
        df_holdings["date_dt"] = pd.to_datetime(df_holdings["date"])
        df_holdings = df_holdings.drop(columns=["date"])
        
        df_merged = pd.merge_asof(df_merged.sort_values("date_dt"), df_holdings.sort_values("date_dt"), on="date_dt", direction="backward")
        df_merged = df_merged.drop(columns=["date_dt"])
    else:
        for col in ["promoter_pct", "fii_pct", "dii_pct", "mutual_fund_pct", "retail_pct", "fii_change_qoq", "dii_change_qoq", "promoter_change_qoq"]:
            df_merged[col] = np.nan

    # 6. Fetch news sentiment (mock or actual)
    news = db.query(News).filter(News.stock_id == stock_id).all()
    if news:
        df_news = pd.DataFrame([{
            "published_date": n.published_at.date() if n.published_at else date.today(),
            "sentiment_score": float(n.sentiment_score) if n.sentiment_score is not None else 0.0
        } for n in news])
        
        # Calculate daily sentiment averages
        df_daily_sentiment = df_news.groupby("published_date").agg(
            daily_sentiment_score=("sentiment_score", "mean"),
            news_count=("sentiment_score", "count"),
            pos_ratio=("sentiment_score", lambda x: sum(x > 0.1) / len(x) if len(x) > 0 else 0.0)
        ).reset_index()
        
        df_daily_sentiment.rename(columns={"published_date": "date"}, inplace=True)
        
        df_merged = pd.merge(df_merged, df_daily_sentiment, on="date", how="left")
    else:
        df_merged["daily_sentiment_score"] = np.nan
        df_merged["news_count"] = 0.0
        df_merged["pos_ratio"] = np.nan
        
    # Standardize news features
    df_merged["daily_sentiment_score"] = df_merged["daily_sentiment_score"].fillna(0.0)
    df_merged["weekly_sentiment_avg"] = df_merged["daily_sentiment_score"].rolling(7, min_periods=1).mean().fillna(0.0)
    df_merged["news_count_7d"] = df_merged["news_count"].rolling(7, min_periods=1).sum().fillna(0.0)
    df_merged["positive_news_ratio_7d"] = df_merged["pos_ratio"].rolling(7, min_periods=1).mean().fillna(0.0)
    df_merged["sentiment_momentum"] = df_merged["daily_sentiment_score"] - df_merged["weekly_sentiment_avg"]
    
    # Clean up temporary columns
    df_merged.drop(columns=["news_count", "pos_ratio"], errors="ignore", inplace=True)

    # Fill remaining NaNs with forward fill, then backward fill
    df_merged = df_merged.ffill().bfill()
    # Replace any remaining NaNs with 0.0
    df_merged.fillna(0.0, inplace=True)
    
    # 7. Add Target variable for classification (if training)
    if target:
        future_return = (df_merged["close"].shift(-5) / df_merged["close"]) - 1.0
        
        # Labels:
        # BUY (2) if future_return > 0.03
        # SELL (0) if future_return < -0.03
        # HOLD (1) otherwise
        df_merged["target"] = 1 # default HOLD
        df_merged.loc[future_return > 0.03, "target"] = 2
        df_merged.loc[future_return < -0.03, "target"] = 0
        
        # Drop last 5 rows because we don't have future target values
        df_merged = df_merged.iloc[:-5]

    return df_merged
