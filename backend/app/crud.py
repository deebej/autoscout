# backend/app/crud.py

from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional

from app import models, schemas

# Product CRUD operations
def get_product(db: Session, product_id: int):
    return db.query(models.Product).filter(models.Product.id == product_id).first()

def get_product_by_url(db: Session, url: str):
    return db.query(models.Product).filter(models.Product.url == url).first()

def get_products(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Product).offset(skip).limit(limit).all()

def create_product(db: Session, product: schemas.ProductCreate):
    db_product = models.Product(
        name=product.name,
        url=str(product.url),  # Convert HttpUrl to string
        threshold_price=product.threshold_price
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product(db: Session, product_id: int, product: schemas.ProductCreate):
    db_product = get_product(db, product_id)
    if db_product:
        db_product.name = product.name
        db_product.url = str(product.url)
        db_product.threshold_price = product.threshold_price
        db.commit()
        db.refresh(db_product)
    return db_product

def delete_product(db: Session, product_id: int):
    db_product = get_product(db, product_id)
    if db_product:
        db.delete(db_product)
        db.commit()
        return True
    return False

# Price History CRUD operations
def get_price_history(db: Session, product_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.PriceHistory)\
        .filter(models.PriceHistory.product_id == product_id)\
        .order_by(desc(models.PriceHistory.scraped_at))\
        .offset(skip).limit(limit).all()

def create_price_history(db: Session, price_history: schemas.PriceHistoryCreate, product_id: int):
    db_price = models.PriceHistory(
        **price_history.dict(),
        product_id=product_id
    )
    db.add(db_price)
    db.commit()
    db.refresh(db_price)
    return db_price

def get_latest_price(db: Session, product_id: int):
    return db.query(models.PriceHistory)\
        .filter(models.PriceHistory.product_id == product_id)\
        .order_by(desc(models.PriceHistory.scraped_at))\
        .first()