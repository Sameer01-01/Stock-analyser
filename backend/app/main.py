import os
from dotenv import load_dotenv
load_dotenv()

import redis.asyncio as aioredis
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.models.database import engine, Base, get_db
from app.api import auth, stocks, watchlist, screener, cron

# Lifespan manager for FastAPI (replaces startup/shutdown events)
redis_pool = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global redis_pool
    # Initialize Redis connection pool
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    app.state.redis = aioredis.from_url(redis_url, decode_responses=True)
    
    # Run DB creation on startup for absolute safety
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"Error initializing DB tables on startup: {e}")
        
    yield
    # Clean up Redis connection pool
    await app.state.redis.close()

app = FastAPI(
    title="Stock Intelligence API",
    description="AI-Powered Indian Stock Market Intelligence Platform API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In development, allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(stocks.router, prefix="/api/v1/stocks", tags=["Stocks"])
app.include_router(watchlist.router, prefix="/api/v1/watchlist", tags=["Watchlist"])
app.include_router(screener.router, prefix="/api/v1/screener", tags=["Screener"])
app.include_router(cron.router, prefix="/api/v1/cron", tags=["Cron"])

@app.get("/health", tags=["Health"])
@app.get("/api/v1/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    # Check DB connectivity
    db_ok = False
    try:
        db.execute(Base.metadata.tables["stocks"].select().limit(1))
        db_ok = True
    except Exception:
        pass
        
    return {
        "status": "healthy",
        "database": "connected" if db_ok else "disconnected",
        "environment": os.getenv("ENVIRONMENT", "development")
    }
