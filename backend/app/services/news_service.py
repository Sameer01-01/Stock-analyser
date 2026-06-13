import os
import yfinance as yf
import httpx
from bs4 import BeautifulSoup
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
import pandas as pd

from app.models.tables import News
from app.services.stock_service import get_db_stock, clean_symbol
from app.ml.finbert.sentiment import analyze_sentiment

def fetch_news(symbol: str, company_name: str, db: Session) -> list:
    db_stock = get_db_stock(db, symbol)
    yf_symbol = clean_symbol(symbol)
    
    articles = []
    
    # 1. Fetch news via yfinance (built-in, symbol-specific, works without key)
    try:
        ticker = yf.Ticker(yf_symbol)
        yf_news = ticker.news
        if yf_news:
            for item in yf_news:
                pub_time = item.get("providerPublishTime", None)
                pub_dt = datetime.fromtimestamp(pub_time) if pub_time else datetime.utcnow()
                articles.append({
                    "headline": item.get("title", ""),
                    "content": item.get("summary", ""),
                    "source": item.get("publisher", "Yahoo Finance"),
                    "url": item.get("link", ""),
                    "published_at": pub_dt
                })
    except Exception as e:
        print(f"Error fetching news from yfinance for {symbol}: {e}")
        
    # 2. Try scraping RSS feeds as a fallback for general Indian market news
    try:
        # Fetch Economic Times RSS
        rss_url = "https://economictimes.indiatimes.com/markets/stocks/rssfeeds/2146842.xml"
        resp = httpx.get(rss_url, timeout=10.0)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.content, "xml")
            items = soup.find_all("item")
            for item in items:
                title = item.find("title").text if item.find("title") else ""
                link = item.find("link").text if item.find("link") else ""
                pub_date_str = item.find("pubDate").text if item.find("pubDate") else ""
                desc = item.find("description").text if item.find("description") else ""
                
                # Check if stock symbol or company name is in headline
                if symbol.lower() in title.lower() or company_name.lower() in title.lower():
                    pub_dt = datetime.utcnow()
                    if pub_date_str:
                        try:
                            # parse "Fri, 12 Jun 2026 12:00:00 +0530" or similar
                            pub_dt = pd.to_datetime(pub_date_str).to_pydatetime()
                        except Exception:
                            pass
                    articles.append({
                        "headline": title,
                        "content": desc,
                        "source": "Economic Times",
                        "url": link,
                        "published_at": pub_dt
                    })
    except Exception as e:
        print(f"Error scraping RSS news for {symbol}: {e}")
        
    # Deduplicate articles by url/headline
    seen_urls = set()
    deduped_articles = []
    for art in articles:
        url = art["url"]
        headline = art["headline"]
        if not url:
            url = headline
        if url not in seen_urls and headline:
            seen_urls.add(url)
            deduped_articles.append(art)
            
    # Process sentiment using FinBERT & save
    processed_news = []
    for art in deduped_articles[:20]: # Process max 20 articles
        # Check if already in DB
        existing = db.query(News).filter(News.url == art["url"]).first()
        if existing:
            processed_news.append(existing)
            continue
            
        # Sentiment analysis
        sentiment_res = analyze_sentiment(art["headline"] + " " + art["content"])
        
        # Map sentiment scores (positive, negative, neutral)
        score = sentiment_res["score"]
        label = sentiment_res["sentiment"]
        
        # standard sentiment score mapping: positive -> +score, negative -> -score, neutral -> 0
        mapped_score = score
        if label == "negative":
            mapped_score = -score
        elif label == "neutral":
            mapped_score = 0.0
            
        news_item = News(
            stock_id=db_stock.id,
            headline=art["headline"],
            content=art["content"],
            source=art["source"],
            url=art["url"],
            published_at=art["published_at"],
            sentiment=label,
            sentiment_score=mapped_score
        )
        db.add(news_item)
        processed_news.append(news_item)
        
    db.commit()
    return processed_news

def get_daily_sentiment_score(stock_id: int, db: Session, days: int = 7) -> dict:
    # Get all news in last X days
    cutoff = datetime.utcnow() - timedelta(days=days)
    news_items = (
        db.query(News)
        .filter(News.stock_id == stock_id, News.published_at >= cutoff)
        .all()
    )
    
    if not news_items:
        return {
            "daily_sentiment_score": 0.0,
            "weekly_sentiment_avg": 0.0,
            "news_count_7d": 0,
            "positive_news_ratio_7d": 0.0,
            "sentiment_momentum": 0.0
        }
        
    # Calculate scores
    total_score = 0.0
    pos_count = 0
    neg_count = 0
    
    # Sort news by day
    scores_by_day = {}
    for item in news_items:
        dt = item.published_at.date()
        score = float(item.sentiment_score) if item.sentiment_score else 0.0
        
        if score > 0.1:
            pos_count += 1
        elif score < -0.1:
            neg_count += 1
            
        scores_by_day.setdefault(dt, []).append(score)
        
    # Today's sentiment score (or last available day)
    today = date.today()
    todays_scores = scores_by_day.get(today, [])
    if not todays_scores:
        # Fallback to last available day
        sorted_dates = sorted(scores_by_day.keys())
        todays_scores = scores_by_day.get(sorted_dates[-1]) if sorted_dates else [0.0]
        
    daily_score = sum(todays_scores) / len(todays_scores) if todays_scores else 0.0
    
    # Weekly average
    all_scores = [float(item.sentiment_score) for item in news_items if item.sentiment_score is not None]
    weekly_avg = sum(all_scores) / len(all_scores) if all_scores else 0.0
    
    # News count and positive ratio
    news_count = len(news_items)
    pos_ratio = pos_count / news_count if news_count > 0 else 0.0
    
    # Momentum
    momentum = daily_score - weekly_avg
    
    return {
        "daily_sentiment_score": round(daily_score, 4),
        "weekly_sentiment_avg": round(weekly_avg, 4),
        "news_count_7d": news_count,
        "positive_news_ratio_7d": round(pos_ratio, 4),
        "sentiment_momentum": round(momentum, 4)
    }
