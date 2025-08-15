# backend/app/routers/history.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app import crud, models, schemas
from app.database import get_db

router = APIRouter(
    prefix="/products",
    tags=["history"]
)

@router.get("/{product_id}/history", response_model=List[schemas.PriceHistory])
def read_product_history(product_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get full price history for one product"""
    # Check if product exists
    db_product = crud.get_product(db, product_id)
    if db_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Get price history
    price_history = crud.get_price_history(db, product_id, skip=skip, limit=limit)
    return price_history

@router.get("/{product_id}/latest-price", response_model=schemas.PriceHistory)
def read_latest_price(product_id: int, db: Session = Depends(get_db)):
    """Get the latest price for a product"""
    # Check if product exists
    db_product = crud.get_product(db, product_id)
    if db_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Get latest price
    latest_price = crud.get_latest_price(db, product_id)
    if latest_price is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No price history found for this product"
        )
    
    return latest_price