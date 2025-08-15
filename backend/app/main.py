# backend/app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine
from app.models import Base
from app.routers import products, history

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AutoScout",
    description="Track prices and detect great deals on products",
    version="1.0.0"
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # React frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(products.router)
app.include_router(history.router)

@app.get("/")
def root():
    return {"message": "Welcome to AutoScout API!"}

@app.get("/test-amazon-scraper")
def test_amazon_scraper(url: str):
    """Test the Amazon scraper on a specific URL without saving to database"""
    try:
        # Use the scraper to get product data
        from app.scraper import Scraper
        scraper = Scraper()
        product_data = scraper.scrape(url)
        return product_data
    except Exception as e:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error scraping product: {str(e)}"
        )
