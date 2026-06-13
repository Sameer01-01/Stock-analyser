"""Mock data service for testing frontend UI without real data fetching"""
import random
from datetime import datetime, timedelta
import math

def generate_price_history(symbol: str, days: int = 252) -> list:
    """Generate realistic price history for testing"""
    prices = []
    base_price = 3000 + (hash(symbol) % 3000)
    current = base_price
    date = datetime.now() - timedelta(days=days)
    
    for _ in range(days):
        daily_change = (random.random() - 0.5) * 50  # ±2.5% daily volatility
        current = current + daily_change
        current = max(current, 100)  # Keep price reasonable
        
        prices.append({
            "date": date.isoformat(),
            "open": round(current - 10, 2),
            "high": round(current + 30, 2),
            "low": round(current - 40, 2),
            "close": round(current, 2),
            "volume": random.randint(1000000, 50000000),
            "symbol": symbol
        })
        date += timedelta(days=1)
    
    return prices

def generate_technical_indicators(symbol: str) -> dict:
    """Generate realistic technical indicators"""
    base = 3000 + (hash(symbol) % 3000)
    return {
        "symbol": symbol,
        "date": datetime.now().isoformat(),
        "rsi": round(random.uniform(35, 75), 2),
        "macd": round(random.uniform(-50, 50), 2),
        "signal": round(random.uniform(-50, 50), 2),
        "histogram": round(random.uniform(-30, 30), 2),
        "sma_20": round(base + random.uniform(-100, 100), 2),
        "sma_50": round(base + random.uniform(-100, 100), 2),
        "sma_200": round(base + random.uniform(-100, 100), 2),
        "bollinger_upper": round(base + 300, 2),
        "bollinger_lower": round(base - 300, 2),
        "bollinger_middle": round(base, 2),
    }

def generate_fundamentals(symbol: str) -> dict:
    """Generate realistic fundamental data"""
    return {
        "symbol": symbol,
        "pe_ratio": round(random.uniform(10, 40), 2),
        "pb_ratio": round(random.uniform(1, 8), 2),
        "roe": round(random.uniform(5, 25), 2),
        "roa": round(random.uniform(2, 15), 2),
        "debt_to_equity": round(random.uniform(0.3, 2.0), 2),
        "current_ratio": round(random.uniform(1.0, 3.0), 2),
        "earnings_per_share": round(random.uniform(5, 150), 2),
        "book_value_per_share": round(random.uniform(50, 500), 2),
        "dividend_yield": round(random.uniform(0.5, 5.0), 2),
        "revenue": random.randint(1000000000, 500000000000),
        "net_profit": random.randint(100000000, 50000000000),
    }

def generate_holdings(symbol: str) -> dict:
    """Generate FII/DII holdings data"""
    return {
        "symbol": symbol,
        "fii_holding": round(random.uniform(5, 40), 2),
        "dii_holding": round(random.uniform(10, 50), 2),
        "promoter_holding": round(random.uniform(20, 75), 2),
        "public_holding": round(random.uniform(5, 50), 2),
        "fii_change_1m": round(random.uniform(-5, 5), 2),
        "dii_change_1m": round(random.uniform(-5, 5), 2),
    }

def generate_news(symbol: str, count: int = 10) -> list:
    """Generate mock news items"""
    headlines = [
        f"{symbol} rises on strong Q3 earnings",
        f"{symbol} announces dividend payout",
        f"Analyst upgrades {symbol} to BUY",
        f"{symbol} surpasses revenue expectations",
        f"Market watchers bullish on {symbol}",
        f"{symbol} leads sector gains",
        f"{symbol} receives regulatory approval",
        f"Fund managers increase {symbol} holdings",
        f"{symbol} stock splits announced",
        f"{symbol} reveals new product line",
        f"Institutional buying in {symbol}",
        f"{symbol} outperforms index",
    ]
    
    news = []
    for i in range(count):
        sentiment = random.choice(["positive", "neutral", "negative"])
        score = random.uniform(0.5, 1.0) if sentiment == "positive" else random.uniform(-1.0, -0.5) if sentiment == "negative" else random.uniform(-0.2, 0.2)
        
        news.append({
            "title": headlines[i % len(headlines)],
            "source": random.choice(["Reuters", "Bloomberg", "CNBC", "ETMarkets", "MoneyControl"]),
            "date": (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat(),
            "sentiment": sentiment,
            "sentiment_score": round(score, 2),
            "link": f"https://example.com/news/{i}",
            "symbol": symbol
        })
    
    return news

def generate_prediction(symbol: str) -> dict:
    """Generate ML prediction data"""
    pred = random.choice(["BUY", "HOLD", "SELL"])
    confidence = round(random.uniform(0.6, 1.0), 2)
    target_price = 3000 + (hash(symbol) % 3000) + random.uniform(-500, 500)
    
    return {
        "symbol": symbol,
        "recommendation": pred,
        "confidence": confidence,
        "target_price": round(target_price, 2),
        "upside_downside": round((target_price - 3000) / 3000 * 100, 2),
        "factors": {
            "technical": random.choice(["Bullish", "Neutral", "Bearish"]),
            "fundamental": random.choice(["Bullish", "Neutral", "Bearish"]),
            "sentiment": random.choice(["Bullish", "Neutral", "Bearish"]),
        },
        "holding_impact": round(random.uniform(-2, 2), 2),
        "explanation": "Based on technical analysis, fundamental ratios, and market sentiment"
    }

def generate_shap_values() -> dict:
    """Generate SHAP explainability data"""
    return {
        "rsi": round(random.uniform(-0.5, 0.5), 3),
        "macd": round(random.uniform(-0.5, 0.5), 3),
        "pe_ratio": round(random.uniform(-0.5, 0.5), 3),
        "roe": round(random.uniform(-0.5, 0.5), 3),
        "sentiment": round(random.uniform(-0.5, 0.5), 3),
        "fii_change": round(random.uniform(-0.5, 0.5), 3),
    }

MOCK_STOCKS = {
    "RELIANCE": {"name": "Reliance Industries", "sector": "Energy"},
    "TCS": {"name": "Tata Consultancy Services", "sector": "IT"},
    "INFY": {"name": "Infosys Ltd", "sector": "IT"},
    "HDFCBANK": {"name": "HDFC Bank Ltd", "sector": "Banking"},
    "ZOMATO": {"name": "Zomato Ltd", "sector": "Internet"},
    "WIPRO": {"name": "Wipro Ltd", "sector": "IT"},
    "ICICIBANK": {"name": "ICICI Bank Ltd", "sector": "Banking"},
    "LT": {"name": "Larsen & Toubro", "sector": "Engineering"},
    "MARUTI": {"name": "Maruti Suzuki India", "sector": "Automotive"},
    "BAJAJFINSV": {"name": "Bajaj Finserv", "sector": "Finance"},
}
