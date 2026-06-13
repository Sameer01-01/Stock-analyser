import pandas as pd
import numpy as np
import ta
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from datetime import date, timedelta

from app.models.tables import Price, TechnicalIndicator, Signal
from app.services.stock_service import get_db_stock

def calculate_technicals(symbol: str, db: Session) -> dict:
    db_stock = get_db_stock(db, symbol)
    
    # Load all historical prices for stock
    prices = (
        db.query(Price)
        .filter(Price.stock_id == db_stock.id)
        .order_by(Price.date.asc())
        .all()
    )
    
    if len(prices) < 20: # We need at least some data
        return {}
        
    # Build DataFrame
    df = pd.DataFrame([
        {
            "date": p.date,
            "open": float(p.open) if p.open else 0.0,
            "high": float(p.high) if p.high else 0.0,
            "low": float(p.low) if p.low else 0.0,
            "close": float(p.close) if p.close else 0.0,
            "volume": float(p.volume) if p.volume else 0.0,
        }
        for p in prices
    ])
    
    # Calculate indicators using ta package
    close_series = df["close"]
    high_series = df["high"]
    low_series = df["low"]
    volume_series = df["volume"]
    
    # RSI
    df["rsi_14"] = ta.momentum.RSIIndicator(close=close_series, window=14).rsi()
    
    # MACD
    macd_indicator = ta.trend.MACD(close=close_series, window_slow=26, window_fast=12, window_sign=9)
    df["macd"] = macd_indicator.macd()
    df["macd_signal"] = macd_indicator.macd_signal()
    df["macd_hist"] = macd_indicator.macd_diff()
    
    # Moving Averages
    df["ma_20"] = ta.trend.sma_indicator(close=close_series, window=20)
    df["ma_50"] = ta.trend.sma_indicator(close=close_series, window=50)
    df["ma_100"] = ta.trend.sma_indicator(close=close_series, window=100)
    df["ma_200"] = ta.trend.sma_indicator(close=close_series, window=200)
    
    # Bollinger Bands
    bb_indicator = ta.volatility.BollingerBands(close=close_series, window=20, window_dev=2)
    df["bb_upper"] = bb_indicator.bollinger_hband()
    df["bb_lower"] = bb_indicator.bollinger_lband()
    df["bb_middle"] = bb_indicator.bollinger_mavg()
    
    # ATR
    df["atr_14"] = ta.volatility.AverageTrueRange(high=high_series, low=low_series, close=close_series, window=14).average_true_range()
    
    # Volume SMA 30
    df["volume_sma_30"] = ta.trend.sma_indicator(close=volume_series, window=30)
    
    # Clean NaNs to None for DB compatibility
    df = df.replace({np.nan: None})
    
    indicators_to_insert = []
    signals_to_insert = []
    
    # Loop and upsert into database
    for idx, row in df.iterrows():
        dt = row["date"]
        
        indicators_to_insert.append({
            "stock_id": db_stock.id,
            "date": dt,
            "rsi_14": float(row["rsi_14"]) if row["rsi_14"] is not None else None,
            "macd": float(row["macd"]) if row["macd"] is not None else None,
            "macd_signal": float(row["macd_signal"]) if row["macd_signal"] is not None else None,
            "macd_hist": float(row["macd_hist"]) if row["macd_hist"] is not None else None,
            "ma_20": float(row["ma_20"]) if row["ma_20"] is not None else None,
            "ma_50": float(row["ma_50"]) if row["ma_50"] is not None else None,
            "ma_100": float(row["ma_100"]) if row["ma_100"] is not None else None,
            "ma_200": float(row["ma_200"]) if row["ma_200"] is not None else None,
            "bb_upper": float(row["bb_upper"]) if row["bb_upper"] is not None else None,
            "bb_lower": float(row["bb_lower"]) if row["bb_lower"] is not None else None,
            "bb_middle": float(row["bb_middle"]) if row["bb_middle"] is not None else None,
            "atr_14": float(row["atr_14"]) if row["atr_14"] is not None else None,
            "volume_sma_30": int(row["volume_sma_30"]) if row["volume_sma_30"] is not None else None,
        })
        
        # Generate Signals for the latest rows or all rows?
        # We can detect signals and save them to `signals` table. Let's do it for the last 5 days to ensure we don't miss anything, or do it for the current row.
        # Let's write signal detection helper:
        if idx > 0:
            detect_and_add_signals(db_stock.id, dt, row, df.iloc[idx - 1], signals_to_insert)

    # Bulk upsert indicators
    for chunk in range(0, len(indicators_to_insert), 1000):
        sub_chunk = indicators_to_insert[chunk:chunk + 1000]
        stmt = insert(TechnicalIndicator).values(sub_chunk)
        stmt = stmt.on_conflict_do_update(
            index_elements=["stock_id", "date"],
            set_={
                "rsi_14": stmt.excluded.rsi_14,
                "macd": stmt.excluded.macd,
                "macd_signal": stmt.excluded.macd_signal,
                "macd_hist": stmt.excluded.macd_hist,
                "ma_20": stmt.excluded.ma_20,
                "ma_50": stmt.excluded.ma_50,
                "ma_100": stmt.excluded.ma_100,
                "ma_200": stmt.excluded.ma_200,
                "bb_upper": stmt.excluded.bb_upper,
                "bb_lower": stmt.excluded.bb_lower,
                "bb_middle": stmt.excluded.bb_middle,
                "atr_14": stmt.excluded.atr_14,
                "volume_sma_30": stmt.excluded.volume_sma_30,
            }
        )
        db.execute(stmt)
    db.commit()
    
    # Store detected signals for latest dates
    if signals_to_insert:
        # Deduplicate signals by date + type
        for sig in signals_to_insert[-20:]: # only save recent signals to DB
            existing_signal = db.query(Signal).filter(
                Signal.stock_id == sig["stock_id"],
                Signal.signal_date == sig["signal_date"],
                Signal.signal_type == sig["signal_type"]
            ).first()
            if not existing_signal:
                db_signal = Signal(**sig)
                db.add(db_signal)
        db.commit()
        
    # Return latest indicators dict
    latest_row = df.iloc[-1].to_dict()
    return latest_row

def detect_and_add_signals(stock_id: int, dt: date, row: dict, prev_row: dict, signals_list: list):
    # RSI Signals
    rsi = row["rsi_14"]
    prev_rsi = prev_row["rsi_14"]
    if rsi is not None:
        if rsi < 30 and (prev_rsi is None or prev_rsi >= 30):
            signals_list.append({
                "stock_id": stock_id,
                "signal_date": dt,
                "signal_type": "RSI_OVERSOLD",
                "signal_value": float(rsi),
                "description": f"RSI crossed below 30 into oversold territory ({round(rsi, 2)})",
                "is_bullish": True
            })
        elif rsi > 70 and (prev_rsi is None or prev_rsi <= 70):
            signals_list.append({
                "stock_id": stock_id,
                "signal_date": dt,
                "signal_type": "RSI_OVERBOUGHT",
                "signal_value": float(rsi),
                "description": f"RSI crossed above 70 into overbought territory ({round(rsi, 2)})",
                "is_bullish": False
            })

    # MACD Crossovers
    macd = row["macd"]
    macd_signal = row["macd_signal"]
    prev_macd = prev_row["macd"]
    prev_macd_signal = prev_row["macd_signal"]
    if macd is not None and macd_signal is not None and prev_macd is not None and prev_macd_signal is not None:
        if prev_macd <= prev_macd_signal and macd > macd_signal:
            signals_list.append({
                "stock_id": stock_id,
                "signal_date": dt,
                "signal_type": "MACD_CROSSOVER",
                "signal_value": float(macd),
                "description": "Bullish MACD crossover: MACD crossed above signal line",
                "is_bullish": True
            })
        elif prev_macd >= prev_macd_signal and macd < macd_signal:
            signals_list.append({
                "stock_id": stock_id,
                "signal_date": dt,
                "signal_type": "MACD_CROSSOVER",
                "signal_value": float(macd),
                "description": "Bearish MACD crossover: MACD crossed below signal line",
                "is_bullish": False
            })

    # MA Crossovers (Golden Cross / Death Cross)
    ma50 = row["ma_50"]
    ma200 = row["ma_200"]
    prev_ma50 = prev_row["ma_50"]
    prev_ma200 = prev_row["ma_200"]
    if ma50 is not None and ma200 is not None and prev_ma50 is not None and prev_ma200 is not None:
        if prev_ma50 <= prev_ma200 and ma50 > ma200:
            signals_list.append({
                "stock_id": stock_id,
                "signal_date": dt,
                "signal_type": "GOLDEN_CROSS",
                "signal_value": float(ma50),
                "description": "Bullish Golden Cross: 50-day MA crossed above 200-day MA",
                "is_bullish": True
            })
        elif prev_ma50 >= prev_ma200 and ma50 < ma200:
            signals_list.append({
                "stock_id": stock_id,
                "signal_date": dt,
                "signal_type": "DEATH_CROSS",
                "signal_value": float(ma50),
                "description": "Bearish Death Cross: 50-day MA crossed below 200-day MA",
                "is_bullish": False
            })

    # Bollinger Bands
    close = row["close"]
    bb_lower = row["bb_lower"]
    bb_upper = row["bb_upper"]
    if close is not None:
        if bb_lower is not None and close <= bb_lower:
            signals_list.append({
                "stock_id": stock_id,
                "signal_date": dt,
                "signal_type": "BB_BOTTOM",
                "signal_value": float(close),
                "description": f"Price touched lower Bollinger Band ({round(close, 2)})",
                "is_bullish": True
            })
        elif bb_upper is not None and close >= bb_upper:
            signals_list.append({
                "stock_id": stock_id,
                "signal_date": dt,
                "signal_type": "BB_TOP",
                "signal_value": float(close),
                "description": f"Price touched upper Bollinger Band ({round(close, 2)})",
                "is_bullish": False
            })

    # Volume Spike
    vol = row["volume"]
    vol_sma = row["volume_sma_30"]
    if vol is not None and vol_sma is not None and vol_sma > 0:
        if vol > 1.5 * vol_sma:
            signals_list.append({
                "stock_id": stock_id,
                "signal_date": dt,
                "signal_type": "VOLUME_SPIKE",
                "signal_value": float(vol),
                "description": f"Volume spike detected: {round(vol / vol_sma, 1)}x of 30-day average",
                "is_bullish": True
            })
