# Script to update product prices
from app.database import SessionLocal
from app.models import Product, PriceHistory
from app.scraper import Scraper
from app.database import engine
from app.models import Base

# Ensure tables exist before running this script
Base.metadata.create_all(bind=engine)

def update_prices():
    db = SessionLocal()
    scraper = Scraper()
    print('Updating product prices...')
    
    for p in db.query(Product).all():
        try:
            print(f'Scraping {p.name} ({p.url})')
            product_data = scraper.scrape(p.url)
            print(f'Got price: {product_data["price"]}')
            
            new_price = PriceHistory(
                product_id=p.id,
                price=product_data["price"],
                scraped_at=product_data["scraped_at"],
                is_good_deal=scraper.check_if_good_deal(product_data["price"], p.threshold_price)
            )
            
            db.add(new_price)
            db.commit()
            print(f'Added new price history for {p.name}')
        except Exception as e:
            print(f'Error updating {p.name}: {str(e)}')
    
    db.close()
    print('Done updating prices.')

if __name__ == "__main__":
    update_prices()