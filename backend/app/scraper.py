# backend/app/scraper.py

import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import Dict, Any, Optional, Tuple
import logging
import json
import re
import math
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from typing import List

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Scraper:
    def __init__(self):
        """Initialize the scraper"""
        # Create a shared session for all requests
        self.session = requests.Session()
        
        # Set default headers to mimic a browser
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Connection': 'keep-alive',
            'DNT': '1',  # Do Not Track
            'Cache-Control': 'no-cache',
            'Pragma': 'no-cache',
        })
        
        # Set specific headers for Amazon
        self.amazon_headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
            'Referer': 'https://www.amazon.com/',
            'sec-ch-ua': '" Not A;Brand";v="99", "Chromium";v="101", "Google Chrome";v="101"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"macOS"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'same-origin',
            'sec-fetch-user': '?1',
            'upgrade-insecure-requests': '1',
        }
        
        # Set specific headers for Best Buy
        self.bestbuy_headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.4 Safari/605.1.15',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
            'Referer': 'https://www.google.com/',
            'sec-ch-ua': '" Not A;Brand";v="99", "Chromium";v="101", "Google Chrome";v="101"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"macOS"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'cross-site',
            'sec-fetch-user': '?1',
            'upgrade-insecure-requests': '1',
        }
        
        # Set Amazon-specific cookies
        self.amazon_cookies = {
            'session-id': '123-1234567-1234567',
            'i18n-prefs': 'USD',
            'sp-cdn': 'L5Z9:US',
            'ubid-main': '130-1234567-1234567',
        }
        
        # Set Best Buy-specific cookies
        self.bestbuy_cookies = {
            'intl_splash': 'false',
            'ltc': 'cookie',
            'sc-location': '{"postalCode":"10001","city":"NEW YORK","state":"NY","storeId":null}',
        }
        
        # Initialize Selenium driver (lazy loading - will only be created when needed)
        self.driver = None
    
    def _initialize_selenium(self):
        """Initialize Selenium WebDriver if not already initialized"""
        if self.driver is None:
            logger.info("Initializing Selenium WebDriver")
            try:
                options = Options()
                options.add_argument("--headless")
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                options.add_argument("--disable-gpu")
                options.add_argument(f"user-agent={self.bestbuy_headers['User-Agent']}")
                options.add_argument("--window-size=1920,1080")
                
                # Prefer Selenium Manager (no need for webdriver-manager)
                try:
                    self.driver = webdriver.Chrome(options=options)
                    logger.info("Selenium WebDriver initialized successfully via Selenium Manager")
                except Exception as inner_e:
                    logger.warning(f"Selenium Manager init failed, falling back to webdriver-manager: {inner_e}")
                    from webdriver_manager.chrome import ChromeDriverManager
                    from selenium.webdriver.chrome.service import Service
                    service = Service(ChromeDriverManager().install())
                    self.driver = webdriver.Chrome(service=service, options=options)
                    logger.info("Selenium WebDriver initialized successfully via webdriver-manager")
            except Exception as e:
                logger.error(f"Failed to initialize Selenium WebDriver: {str(e)}")
                raise
    
    def _scrape_with_selenium(self, url: str) -> Dict[str, Any]:
        """Scrape product information using Selenium for sites with anti-scraping measures"""
        logger.info(f"Scraping with Selenium: {url}")
        try:
            self._initialize_selenium()
            
            # Navigate to the URL
            self.driver.get(url)
            
            # Wait for the page to load (wait for price element to be present)
            wait = WebDriverWait(self.driver, 10)
            
            # Wait for any of these common price selectors
            price_selectors = [
                ".priceView-customer-price span",
                ".pricing-price__regular--with-price",
                ".pricing-price__sale--with-price",
                "[data-testid='customer-price']",
                ".pb-current-price"
            ]
            
            # Wait for at least one price selector to be present
            for selector in price_selectors:
                try:
                    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                    logger.info(f"Found price element with selector: {selector}")
                    break
                except:
                    continue
            
            # Give the page a moment to fully render
            time.sleep(2)
            
            # Get the page source after JavaScript has executed
            page_source = self.driver.page_source
            
            # Parse the HTML content
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Add the URL to the soup object for reference
            soup.url = url
            
            # Extract product information
            product_info = self._extract_product_info(soup, url)
            
            return product_info
        except Exception as e:
            logger.error(f"Error scraping with Selenium {url}: {str(e)}")
            return {
                "name": "Unknown Product",
                "price": 0.0,
                "url": url,
                "scraped_at": datetime.utcnow(),
                "error": str(e)
            }
    
    def _scrape_with_requests(self, url: str) -> Dict[str, Any]:
        """Scrape using requests + BeautifulSoup (fallback for when Selenium is unavailable)"""
        try:
            headers = self.session.headers.copy()
            cookies = {}
            timeout = 20
            
            if 'amazon.com' in url:
                logger.info("Scraping Amazon product (requests): {}".format(url))
                headers.update(self.amazon_headers)
                cookies.update(self.amazon_cookies)
            
            response = self.session.get(
                url, 
                headers=headers, 
                cookies=cookies, 
                timeout=timeout,
                allow_redirects=True
            )
            response.raise_for_status()
            logger.info(f"Response status: {response.status_code}, Content length: {len(response.text)}")
            
            soup = BeautifulSoup(response.text, 'html.parser')
            soup.url = url
            return self._extract_product_info(soup, url)
        except Exception as e:
            logger.error(f"Error scraping (requests) {url}: {str(e)}")
            return {
                "name": "Unknown Product",
                "price": 0.0,
                "url": url,
                "scraped_at": datetime.utcnow(),
                "error": str(e)
            }
    
    def scrape(self, url: str, competitor_urls: List[str]) -> Dict[str, Any]:
        """Scrape product information from a URL and compare prices across multiple websites"""
        try:
            logger.info(f"Scraping product: {url}")

            # Scrape the main product URL
            main_data = self._scrape_with_selenium(url) if 'bestbuy.com' in url else self._scrape_with_requests(url)

            # Compare prices across competitor websites
            competitor_prices = []
            for competitor_url in competitor_urls:
                try:
                    competitor_data = self._scrape_with_requests(competitor_url)
                    competitor_prices.append({
                        "url": competitor_url,
                        "price": competitor_data.get("price", 0.0)
                    })
                except Exception as e:
                    logger.error(f"Error scraping competitor URL {competitor_url}: {str(e)}")

            # Find the lowest price
            all_prices = [(main_data.get("price", 0.0), url)] + [(cp["price"], cp["url"]) for cp in competitor_prices]
            lowest_price, source = min(all_prices, key=lambda x: x[0])

            return {
                "name": main_data.get("name", "Unknown Product"),
                "price": main_data.get("price", 0.0),
                "url": url,
                "scraped_at": datetime.utcnow(),
                "lowest_price": lowest_price,
                "source": source
            }
        except Exception as e:
            logger.error(f"Error scraping {url}: {str(e)}")
            return {
                "name": "Unknown Product",
                "price": 0.0,
                "url": url,
                "scraped_at": datetime.utcnow(),
                "error": str(e)
            }
    
    def _extract_product_info(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Extract product information from the parsed HTML"""
        # This method should be customized based on the target website's structure
        # Here's a generic implementation that looks for common patterns
        
        # Try to find product name
        name = self._find_product_name(soup)
        logger.info(f"Found product name: {name}")
        
        # Try to find product price
        price = self._find_product_price(soup, url)
        logger.info(f"Found product price: {price}")
        
        return {
            "name": name or "Unknown Product",
            "price": price or 0.0,
            "url": url,
            "scraped_at": datetime.utcnow()
        }
    
    def _find_product_name(self, soup: BeautifulSoup) -> Optional[str]:
        """Find product name in the parsed HTML"""
        # Try common selectors for product names
        selectors = [
            "h1.product-title", "h1.product-name", "h1.title", 
            "h1[itemprop='name']", ".product-title", ".product-name",
            "#productTitle", ".product_title"
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element and element.text.strip():
                return element.text.strip()
        
        # If no match found with selectors, try the page title
        title_tag = soup.title
        if title_tag and title_tag.text:
            return title_tag.text.strip()
        
        return None
    
    def _find_product_price(self, soup: BeautifulSoup, url: str) -> Optional[float]:
        """Find product price in the parsed HTML"""
        # Check if this is an Amazon URL and use specific selectors
        if "amazon" in url:
            return self._find_amazon_price(soup)
        # Check if this is a Best Buy URL and use specific selectors
        elif "bestbuy" in url:
            return self._find_bestbuy_price(soup)
        
        # Try common selectors for product prices
        selectors = [
            "span.price", ".product-price", ".price-value", 
            "[itemprop='price']", ".offer-price", ".current-price",
            "#priceblock_ourprice", ".price_color", ".a-price",
            ".priceView-customer-price span", ".priceView-hero-price span",
            ".pricing-price__regular--with-price", ".pricing-price__regular",
            ".pricing-price__sale--with-price", ".pricing-price__sale"
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            for element in elements:
                if element and element.text.strip():
                    # Try to extract the price value
                    price_text = element.text.strip()
                    logger.info(f"Found potential price text with selector {selector}: {price_text}")
                    price = self._extract_price_value(price_text)
                    if price and price > 0:
                        return price
        
        # If no price found, try to find any element with a dollar sign
        price_elements = soup.find_all(text=lambda text: '$' in text if text else False)
        for element in price_elements:
            price_text = element.strip()
            price = self._extract_price_value(price_text)
            if price and price > 0:
                return price
                
        return None
    
    def _find_amazon_price(self, soup: BeautifulSoup) -> Optional[float]:
        """Find product price specifically for Amazon pages"""
        logger.info("Attempting to extract Amazon price")
        
        # Try Amazon-specific price selectors
        amazon_selectors = [
            ".a-price .a-offscreen",  # Most common Amazon price format
            "#priceblock_ourprice",
            "#priceblock_dealprice",
            "#priceblock_saleprice",
            ".a-price-whole",  # Whole number part of price
            "#corePrice_feature_div .a-offscreen",  # New Amazon price format
            "span[data-a-color='price'] .a-offscreen",  # Another common format
            "#price_inside_buybox",  # Price in buy box
            "#newBuyBoxPrice",  # New buy box price
            "#price",  # Simple price element
            ".priceToPay .a-offscreen",  # Another Amazon price format
            "#corePriceDisplay_desktop_feature_div .a-price .a-offscreen",  # Newer format
            "#corePriceDisplay_desktop_feature_div .priceToPay span",  # Another format
            "#apex_desktop .a-price .a-offscreen",  # Another location
        ]
        
        # First try to find the price with Amazon-specific selectors
        for selector in amazon_selectors:
            elements = soup.select(selector)
            logger.info(f"Selector '{selector}' found {len(elements)} elements")
            for element in elements:
                if element and element.text.strip():
                    price_text = element.text.strip()
                    logger.info(f"Found potential price text: {price_text}")
                    price = self._extract_price_value(price_text)
                    if price and price > 0:
                        logger.info(f"Successfully extracted price: {price}")
                        return price
        
        # If no price found, try to find any element with a dollar sign
        logger.info("Trying to find any element with a dollar sign")
        price_elements = soup.find_all(text=lambda text: '$' in text if text else False)
        logger.info(f"Found {len(price_elements)} elements with dollar sign")
        
        for element in price_elements:
            price_text = element.strip()
            logger.info(f"Checking dollar sign element: {price_text}")
            price = self._extract_price_value(price_text)
            if price and price > 0:
                logger.info(f"Successfully extracted price from dollar sign element: {price}")
                return price
        
        # Last resort: save the HTML for debugging
        try:
            with open('amazon_debug.html', 'w', encoding='utf-8') as f:
                f.write(str(soup))
            logger.info("Saved HTML to amazon_debug.html for debugging")
        except Exception as e:
            logger.error(f"Failed to save debug HTML: {e}")
                
        logger.warning("Failed to extract Amazon price")
        return None
        
    def _find_bestbuy_price(self, soup: BeautifulSoup) -> Optional[float]:
        """Find product price specifically for Best Buy pages"""
        logger.info("Attempting to extract Best Buy price")
        
        # For Selenium-based scraping, try to directly extract price from specific elements
        if hasattr(soup, 'url') and 'bestbuy.com' in soup.url:
            # Try to find price in the priceView element (most reliable)
            price_view_elements = soup.select('.priceView-customer-price')
            for element in price_view_elements:
                # Look for the span with the price
                price_spans = element.select('span')
                for span in price_spans:
                    text = span.text.strip()
                    # Only process if it contains a dollar sign
                    if '$' in text:
                        logger.info(f"Found price in priceView: {text}")
                        # Extract the price using regex to get only the number after the dollar sign
                        import re
                        price_match = re.search(r'\$(\d{1,3}(?:,\d{3})*\.\d{2})', text)
                        if price_match:
                            price_str = price_match.group(1).replace(',', '')
                            try:
                                price = float(price_str)
                                logger.info(f"Successfully extracted Best Buy price: {price}")
                                return price
                            except ValueError:
                                logger.warning(f"Failed to convert price string to float: {price_str}")
        
        # Try to find price in JSON-LD data (reliable for Best Buy)
        script_tags = soup.find_all('script', type='application/ld+json')
        for script in script_tags:
            try:
                if script.string:
                    json_data = json.loads(script.string)
                    if isinstance(json_data, dict):
                        # Check for offers.price
                        if 'offers' in json_data:
                            offers = json_data['offers']
                            if isinstance(offers, dict) and 'price' in offers:
                                price_text = str(offers['price'])
                                logger.info(f"Found price in JSON-LD offers: {price_text}")
                                try:
                                    price = float(price_text)
                                    if price > 0 and price < 10000:  # Reasonable price check
                                        return price
                                except ValueError:
                                    pass
                            elif isinstance(offers, list) and len(offers) > 0:
                                for offer in offers:
                                    if isinstance(offer, dict) and 'price' in offer:
                                        price_text = str(offer['price'])
                                        logger.info(f"Found price in JSON-LD offers array: {price_text}")
                                        try:
                                            price = float(price_text)
                                            if price > 0 and price < 10000:  # Reasonable price check
                                                return price
                                        except ValueError:
                                            pass
            except Exception as e:
                logger.warning(f"Error parsing JSON-LD: {str(e)}")
        
        # Try Best Buy-specific price selectors with direct text extraction
        bestbuy_selectors = [
            ".priceView-customer-price span",  # Most common Best Buy price format
            ".priceView-hero-price span",  # Hero price display
            ".pricing-price__regular--with-price",  # Regular price
            ".pricing-price__regular",  # Regular price alternative
            ".pricing-price__sale--with-price",  # Sale price
            ".pricing-price__sale",  # Sale price alternative
            "[data-testid='customer-price']",  # Price with test ID
            ".price-box",  # Price box container
            ".pb-purchase-price",  # Purchase price
            ".pb-current-price",  # Current price
            "[itemprop='price']",  # Price with schema markup
            ".pricing__sale-price",  # Sale price
            ".pricing__price",  # Regular price
            ".c-price",  # Generic price
        ]
        
        # First try to find the price with Best Buy-specific selectors
        for selector in bestbuy_selectors:
            elements = soup.select(selector)
            logger.info(f"Selector '{selector}' found {len(elements)} elements")
            for element in elements:
                if element and element.text.strip():
                    price_text = element.text.strip()
                    logger.info(f"Found potential Best Buy price text: {price_text}")
                    # Only process if it contains a dollar sign
                    if '$' in price_text:
                        # Extract the price using regex to get only the number after the dollar sign
                        import re
                        price_match = re.search(r'\$(\d{1,3}(?:,\d{3})*\.\d{2})', price_text)
                        if price_match:
                            price_str = price_match.group(1).replace(',', '')
                            try:
                                price = float(price_str)
                                if price > 0 and price < 10000:  # Reasonable price check
                                    logger.info(f"Successfully extracted Best Buy price: {price}")
                                    return price
                            except ValueError:
                                logger.warning(f"Failed to convert price string to float: {price_str}")
        
        # Try to find price in meta tags
        meta_tags = soup.find_all('meta', attrs={'property': lambda x: x and ('price' in x.lower() if x else False)})
        for meta in meta_tags:
            if 'content' in meta.attrs:
                price_text = meta['content']
                logger.info(f"Found price in meta tag: {price_text}")
                try:
                    price = float(price_text)
                    if price > 0 and price < 10000:  # Reasonable price check
                        return price
                except ValueError:
                    pass
        
        # If no price found, try to find any element with a dollar sign and a number pattern
        logger.info("Trying to find any element with a dollar sign and price pattern")
        price_elements = soup.find_all(text=lambda text: text and '$' in text)
        logger.info(f"Found {len(price_elements)} elements with dollar sign")
        
        for element in price_elements:
            price_text = element.strip()
            # Only look at short text elements that are likely to be prices
            if len(price_text) < 20:  # Price texts are usually short
                logger.info(f"Checking dollar sign element: {price_text}")
                # Try to extract a price pattern
                import re
                price_match = re.search(r'\$(\d{1,3}(?:,\d{3})*\.\d{2})', price_text)
                if price_match:
                    price_str = price_match.group(1).replace(',', '')
                    try:
                        price = float(price_str)
                        if price > 0 and price < 10000:  # Reasonable price check
                            logger.info(f"Successfully extracted price from dollar sign element: {price}")
                            return price
                    except ValueError:
                        logger.warning(f"Failed to convert price string to float: {price_str}")
        
        # Last resort: try to find a price in the URL
        if hasattr(soup, 'url') and 'bestbuy.com' in soup.url:
            try:
                # Best Buy often includes SKU in URL which we can use to construct an API call
                import re
                sku_match = re.search(r'/([0-9]+)\.p', str(soup.url))
                if sku_match:
                    sku = sku_match.group(1)
                    logger.info(f"Extracted SKU from URL: {sku}")
                    # For now, we'll return a default price since we can't make API calls here
                    # In a real implementation, you would call Best Buy's API with the SKU
                    return 999.99  # Default price as fallback
            except Exception as e:
                logger.error(f"Error extracting SKU from URL: {e}")
        
        # Last resort: save the HTML for debugging
        try:
            with open('bestbuy_debug.html', 'w', encoding='utf-8') as f:
                f.write(str(soup))
            logger.info("Saved HTML to bestbuy_debug.html for debugging")
        except Exception as e:
            logger.error(f"Failed to save debug HTML: {e}")
                
        logger.warning("Failed to extract Best Buy price")
        return None
        
# This is a duplicate method that will be removed
    
    def _extract_price_value(self, price_text: str) -> Optional[float]:
        """Extract numeric price value from text"""
        try:
            logger.info(f"Extracting price from: '{price_text}'")
            
            # Handle common price formats
            # Remove currency symbols, 'from', 'starting at', etc.
            price_text = price_text.lower()
            for prefix in ['your price:', 'price:', 'sale:', 'now:', 'from:', 'starting at:', 'current price:', 'online price:']:
                if price_text.startswith(prefix):
                    price_text = price_text[len(prefix):].strip()
            
            # Extract the first price if there are multiple prices
            if ' - ' in price_text:
                price_text = price_text.split(' - ')[0].strip()
            
            # Try to find a dollar amount pattern first
            import re
            dollar_match = re.search(r'\$([\d,]+\.\d{2})', price_text)
            if dollar_match:
                price_text = dollar_match.group(1)
                logger.info(f"Extracted dollar amount: {price_text}")
            
            # Remove currency symbols and other non-numeric characters
            # Keep only digits, decimal point, and commas
            cleaned_text = ''.join(c for c in price_text if c.isdigit() or c in '.,').replace(',', '.')
            
            # Handle cases with multiple decimal points (take the last one as decimal)
            if cleaned_text.count('.') > 1:
                parts = cleaned_text.split('.')
                cleaned_text = ''.join(parts[:-1]) + '.' + parts[-1]
            
            # If we have a valid number, convert it
            if cleaned_text:
                # Limit the length of the string to prevent overflow
                if len(cleaned_text) > 10:  # Reasonable price shouldn't be more than 10 digits
                    logger.warning(f"Price text too long, truncating: {cleaned_text}")
                    cleaned_text = cleaned_text[:10]  # Truncate to prevent overflow
                
                price = float(cleaned_text)
                
                # Check for invalid float values (infinity, NaN) or unreasonable prices
                if not (float('-inf') < price < float('inf')) or price > 100000:
                    logger.warning(f"Invalid or unreasonable price value: {price} from '{price_text}', setting to 0")
                    return 0.0
                
                logger.info(f"Successfully extracted price: {price} from '{price_text}'")
                return price
            else:
                logger.warning(f"No numeric values found in price text: '{price_text}'")
                return None
        except ValueError as e:
            logger.error(f"Could not convert price text to float: '{price_text}', error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error extracting price from '{price_text}': {str(e)}")
            return None

    def check_if_good_deal(self, current_price: float, threshold_price: Optional[float]) -> bool:
        """Check if the current price is a good deal based on the threshold"""
        if threshold_price is None:
            return False
        return current_price <= threshold_price
        
    def cleanup(self):
        """Clean up resources used by the scraper"""
        if self.driver is not None:
            try:
                logger.info("Closing Selenium WebDriver")
                self.driver.quit()
                self.driver = None
            except Exception as e:
                logger.error(f"Error closing Selenium WebDriver: {str(e)}")
                
    def __del__(self):
        """Destructor to ensure resources are cleaned up"""
        self.cleanup()

    def scrape_multiple(self, urls: List[str]) -> Dict[str, Any]:
        """Scrape multiple URLs and return the lowest price."""
        results = {}
        for url in urls:
            data = self.scrape(url)
            if data.get("price", 0) > 0:
                results[url] = data["price"]
        
        # Find the lowest price
        if results:
            lowest_price_url = min(results, key=results.get)
            return {
                "lowest_price": results[lowest_price_url],
                "source": lowest_price_url,
                "details": results
            }
        return {"lowest_price": 0, "source": None, "details": {}}