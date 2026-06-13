import pytest
import pandas as pd
from datetime import date
from sqlalchemy.orm import Session

from app.models.tables import Stock, Price
from app.services.technical_service import calculate_technicals

def test_calculate_technicals(db_session: Session):
    # 1. Create a stock
    stock = Stock(symbol="RELIANCE", name="Reliance Industries", exchange="NSE")
    db_session.add(stock)
    db_session.commit()
    
    # 2. Insert 35 days of dummy close prices (enough to compute MA20 and RSI)
    prices = []
    for i in range(35):
        dt = date(2026, 5, 1) + pd.Timedelta(days=i)
        prices.append(Price(
            stock_id=stock.id,
            date=dt,
            open=100.0 + i,
            high=105.0 + i,
            low=95.0 + i,
            close=100.0 + i, # steadily increasing
            volume=1000000
        ))
        
    db_session.bulk_save_objects(prices)
    db_session.commit()
    
    # 3. Compute indicators
    latest_tech = calculate_technicals("RELIANCE", db_session)
    
    # Assertions
    assert latest_tech is not None
    assert latest_tech["rsi_14"] is not None
    assert latest_tech["ma_20"] is not None
    assert latest_tech["rsi_14"] > 50 # steadily increasing price should lead to higher RSI
