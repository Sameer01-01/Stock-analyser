from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.models.database import get_db
from app.api.auth import get_current_user
from app.models.tables import User, Watchlist, Stock
from app.schemas import schemas
from app.services.stock_service import get_db_stock

router = APIRouter()

@router.get("/", response_model=List[schemas.WatchlistOut])
def get_watchlist(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(Watchlist)
        .filter(Watchlist.user_id == current_user.id)
        .order_by(Watchlist.added_at.desc())
        .all()
    )
    return items

@router.post("/", response_model=schemas.WatchlistOut, status_code=status.HTTP_201_CREATED)
def add_to_watchlist(
    item_in: schemas.WatchlistCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get or create stock
    db_stock = get_db_stock(db, item_in.symbol)
    
    # Check if already exists in watchlist
    existing = db.query(Watchlist).filter(
        Watchlist.user_id == current_user.id,
        Watchlist.stock_id == db_stock.id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Stock is already in watchlist"
        )
        
    watchlist_item = Watchlist(
        user_id=current_user.id,
        stock_id=db_stock.id,
        notes=item_in.notes
    )
    db.add(watchlist_item)
    db.commit()
    db.refresh(watchlist_item)
    return watchlist_item

@router.delete("/{symbol}")
def remove_from_watchlist(
    symbol: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    clean_sym = symbol.replace(".NS", "").upper().strip()
    db_stock = db.query(Stock).filter(Stock.symbol == clean_sym).first()
    
    if not db_stock:
        raise HTTPException(status_code=44, detail="Stock not found")
        
    watchlist_item = db.query(Watchlist).filter(
        Watchlist.user_id == current_user.id,
        Watchlist.stock_id == db_stock.id
    ).first()
    
    if not watchlist_item:
        raise HTTPException(status_code=404, detail="Stock not in watchlist")
        
    db.delete(watchlist_item)
    db.commit()
    return {"message": "Stock removed from watchlist"}
