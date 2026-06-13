import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models.tables import Stock

def test_get_stock_profile_endpoint(client: TestClient, db_session: Session):
    # 1. Create a stock in DB so endpoint can look it up
    stock = Stock(symbol="RELIANCE", name="Reliance Industries", exchange="NSE", sector="Energy", market_cap=2200000000000)
    db_session.add(stock)
    db_session.commit()
    
    # 2. Query endpoint
    response = client.get("/api/v1/stocks/RELIANCE")
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "RELIANCE"
    assert data["sector"] == "Energy"
    assert "current_price" in data
