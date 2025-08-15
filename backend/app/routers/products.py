# backend/app/routers/products.py

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.params import Form
from sqlalchemy.orm import Session
from typing import List

from app import crud, models, schemas
from app.database import get_db
from app.scraper import Scraper

router = APIRouter(
    prefix="/products",
    tags=["products"]
)

scraper = Scraper()

@router.get("/", response_model=List[schemas.ProductWithHistory])
def read_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all tracked products with their price history"""
    products = crud.get_products(db, skip=skip, limit=limit)
    return products

@router.post("/", response_model=schemas.Product, status_code=status.HTTP_201_CREATED)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """Add a new product URL to track and compare prices."""
    competitor_urls = product.competitor_urls  # Assume this is part of the payload
    price_comparison = scraper.scrape(product.url, competitor_urls)

    # Save the product with the lowest price
    db_product = crud.create_product(db, product)
    db_product.lowest_price = price_comparison["lowest_price"]
    db_product.lowest_price_source = price_comparison["source"]
    db.commit()
    return db_product
    # Check if product with this URL already exists
    db_product = crud.get_product_by_url(db, str(product.url))
    if db_product:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product with this URL already exists"
        )
    
    # Scrape initial product data
    try:
        product_data = scraper.scrape(str(product.url))
        
        # Create the product
        db_product = crud.create_product(db, product)
        
        # Create initial price history entry
        price_history = schemas.PriceHistoryCreate(
            price=product_data["price"],
            scraped_at=product_data["scraped_at"],
            is_good_deal=scraper.check_if_good_deal(product_data["price"], product.threshold_price)
        )
        crud.create_price_history(db, price_history, db_product.id)
        
        return db_product
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error scraping product: {str(e)}"
        )

@router.get("/{product_id}", response_model=schemas.Product)
def read_product(product_id: int, db: Session = Depends(get_db)):
    """Get a specific product by ID"""
    db_product = crud.get_product(db, product_id)
    if db_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return db_product

@router.put("/{product_id}", response_model=schemas.Product)
def update_product(product_id: int, product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """Update a product"""
    db_product = crud.update_product(db, product_id, product)
    if db_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return db_product

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """Delete a product"""
    success = crud.delete_product(db, product_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return None

@router.post("/{product_id}/refresh", response_model=schemas.PriceHistory)
def refresh_product(product_id: int, db: Session = Depends(get_db)):
    """Manually refresh product data by scraping the URL again"""
    db_product = crud.get_product(db, product_id)
    if db_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Scrape updated product data
    try:
        product_data = scraper.scrape(db_product.url)
        
        # Create new price history entry
        price_history = crud.create_price_history(
            db=db,
            price_history=schemas.PriceHistoryCreate(
                price=product_data["price"],
                scraped_at=product_data["scraped_at"],
                is_good_deal=scraper.check_if_good_deal(product_data["price"], db_product.threshold_price)
            ),
            product_id=product_id
        )
        return price_history
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error refreshing product: {str(e)}"
        )

@router.post("/test-scraper")
def test_scraper(url: str = Form(...)):
    """Test the scraper on a specific URL without saving to database (form data)"""
    try:
        # Use the scraper to get product data
        product_data = scraper.scrape(url)
        return product_data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error scraping product: {str(e)}"
        )

@router.get("/test-amazon-scraper")
def test_scraper_get(url: str):
    """Test the scraper on a specific URL without saving to database (query param)"""
    try:
        # Use the scraper to get product data
        product_data = scraper.scrape(url)
        return product_data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error scraping product: {str(e)}"
        )