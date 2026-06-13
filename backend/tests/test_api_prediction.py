import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models.tables import Stock, Price
from datetime import date
import pandas as pd

def test_prediction_endpoint(client: TestClient, db_session: Session):
    # 1. Setup a mock stock with 35 days of historical data so feature engineering works
    stock = Stock(symbol="RELIANCE", name="Reliance Industries", exchange="NSE", sector="Energy", market_cap=2200000000000)
    db_session.add(stock)
    db_session.commit()
    
    prices = []
    for i in range(35):
        dt = date(2026, 5, 1) + pd.Timedelta(days=i)
        prices.append(Price(
            stock_id=stock.id,
            date=dt,
            open=1000.0 + i * 10,
            high=1010.0 + i * 10,
            low=990.0 + i * 10,
            close=1005.0 + i * 10,
            volume=5000000
        ))
    db_session.bulk_save_objects(prices)
    db_session.commit()
    
    # 2. Invoke predictions gateway
    response = client.get("/api/v1/stocks/RELIANCE/prediction")
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "RELIANCE"
    assert "recommendation" in data
    assert "confidence" in data
    assert "explanation" in data
    assert "component_scores" in data
