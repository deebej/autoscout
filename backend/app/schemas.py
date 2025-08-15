# backend/app/schemas.py

from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from datetime import datetime

# Product Schemas
class PriceHistoryBase(BaseModel):
    price: float
    scraped_at: datetime
    is_good_deal: bool

class PriceHistoryCreate(PriceHistoryBase):
    pass

class PriceHistory(PriceHistoryBase):
    id: int
    product_id: int
    
    class Config:
        orm_mode = True

class ProductBase(BaseModel):
    name: str
    url: HttpUrl
    threshold_price: Optional[float] = None

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True

class ProductWithHistory(Product):
    price_history: List[PriceHistory] = []
    
    class Config:
        orm_mode = True