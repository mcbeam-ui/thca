#!/usr/bin/env python3
"""
Inventory Monitor Bot - Tracks new products across multiple websites
Sends Telegram notifications when new items are detected
"""

import os
import sqlite3
import time
import json
import hashlib
from datetime import datetime
from typing import List, Dict, Set
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Configuration
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
DATABASE_PATH = 'inventory.db'

# Website configurations
WEBSITES = [
    {
        'name': 'Simply Mary',
        'url': 'https://simplymary.co/collections/all-products',
        'type': 'shopify',
        'selectors': {
            'product_grid': 'div.product-grid',
            'product_item': 'div.product-item',
            'product_link': 'a.product-item__title',
            'product_name': 'a.product-item__title',
            'product_price': 'span.price'
        }
    },
    {
        'name': 'Shop Hello Mary',
        'url': 'https://shophellomary.com/shop/',
        'type': 'woocommerce',
        'selectors': {
            'product_item': 'div.product',
            'product_link': 'a.woocommerce-LoopProduct-link',
            'product_name': 'h2.woocommerce-loop-product__title',
            'product_price': 'span.price'
        }
    },
    {
        'name': 'Southern Harvest Hemp',
        'url': 'https://southernharvesthemp.com/collections/all',
        'type': 'shopify',
        'selectors': {
            'product_item': 'div.product-item',
            'product_link': 'a.product-item__title',
            'product_name': 'a.product-item__title',
            'product_price': 'span.price'
        }
    },
    {
        'name': 'Quantum Exotics',
        'url': 'https://www.quantumexotics.com/category/all-but-no-vips',
        'type': 'wix',
        'use_playwright': True
    },
    {
        'name': 'Blue Ridge Bubble',
        'url': 'https://brbubble.com/shop',
        'type': 'squarespace',
        'use_playwright': True
    },
    {
        'name': 'JGrows420',
        'url': 'https://www.jgrows420.com/s/shop',
        'type': 'squarespace',
        'use_playwright': True
    },
    {
        'name': 'Kache THCa',
        'url': 'https://kachethca.com/',
        'type': 'wordpress_age_gate',
        'use_playwright': True,
        'requires_age_verification': True
    },
    {
        'name': 'Crysp',
        'url': 'https://crysp.co/shop-all/',
        'type': 'custom',
        'use_playwright': True,
        'requires_stealth': True,  # Has anti-bot protection
        'note': 'May require CAPTCHA solving'
    }
]


class InventoryDatabase:
    """Manages SQLite database for tracking products"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                website TEXT NOT NULL,
                product_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                product_url TEXT NOT NULL,
                price TEXT,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                UNIQUE(website, product_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scan_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                website TEXT NOT NULL,
                scan_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                products_found INTEGER,
                new_products INTEGER,
                status TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_existing_products(self, website: str) -> Set[str]:
        """Get set of existing product IDs for a website"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT product_id FROM products WHERE website = ? AND is_active = 1',
            (website,)
        )
        
        product_ids = {row[0] for row in cursor.fetchall()}
        conn.close()
        return product_ids
    
    def add_product(self, website: str, product_id: str, product_name: str, 
                   product_url: str, price: str = None):
        """Add new product to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO products (website, product_id, product_name, product_url, price)
                VALUES (?, ?, ?, ?, ?)
            ''', (website, product_id, product_name, product_url, price))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            # Product already exists, update last_seen
            cursor.execute('''
                UPDATE products 
                SET last_seen = CURRENT_TIMESTAMP, price = ?
                WHERE website = ? AND product_id = ?
            ''', (price, website, product_id))
            conn.commit()
            return False
        finally:
            conn.close()
    
    def record_scan(self, website: str, products_found: int, 
                   new_products: int, status: str = 'success'):
        """Record scan history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO scan_history (website, products_found, new_products, status)
            VALUES (?, ?, ?, ?)
        ''', (website, products_found, new_products, status))
        
        conn.commit()
        conn.close()


class TelegramNotifier:
    """Handles Telegram notifications"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f'https://api.telegram.org/bot{bot_token}/sendMessage'
    
    def send_message(self, message: str):
        """Send message to Telegram"""
        if not self.bot_token or not self.chat_id:
            print("⚠️  Telegram not configured, skipping notification")
            print(f"Message: {message}")
            return
        
        try:
            response = requests.post(
                self.api_url,
                json={
                    'chat_id': self.chat_id,
                    'text': message,
                    'parse_mode': 'HTML',
                    'disable_web_page_preview': False
                },
                timeout=10
            )
            response.raise_for_status()
            print(f"✅ Telegram notification sent")
        except Exception as e:
            print(f"❌ Failed to send Telegram notification: {e}")
    
    def notify_new_products(self, website_name: str, products: List[Dict]):
        """Send notification about new products"""
        if not products:
            return
        
        message = f"🆕 <b>{len(products)} New Product{'s' if len(products) > 1 else ''} on {website_name}!</b>\n\n"
        
        for product in products[:10]:  # Limit to 10 products per message
            name = product.get('name', 'Unknown Product')
            url = product.get('url', '')
            price = product.get('price', '')
            
            message += f"• <a href='{url}'>{name}</a>"
            if price:
                message += f" - {price}"
            message += "\n"
        
        if len(products) > 10:
            message += f"\n... and {len(products) - 10} more products!"
        
        self.send_message(message)


class WebsiteScraper:
    """Handles scraping different website types"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def generate_product_id(self, url: str, name: str) -> str:
        """Generate unique product ID from URL and name"""
        unique_string = f"{url}_{name}"
        return hashlib.md5(unique_string.encode()).hexdigest()[:16]
    
    def scrape_simple_html(self, website: Dict) -> List[Dict]:
        """Scrape websites using requests + BeautifulSoup"""
        products = []
        
        try:
            response = self.session.get(website['url'], timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            if website['type'] == 'shopify':
                products = self._scrape_shopify(soup, website)
            elif website['type'] == 'woocommerce':
                products = self._scrape_woocommerce(soup, website)
            
        except Exception as e:
            print(f"❌ Error scraping {website['name']}: {e}")
        
        return products
    
    def _scrape_shopify(self, soup: BeautifulSoup, website: Dict) -> List[Dict]:
        """Parse Shopify sites"""
        products = []
        
        # Try common Shopify selectors
        product_items = soup.select('.product-item, .product-card, .grid__item, [class*="product"]')
        
        for item in product_items:
            try:
                # Find product link
                link = item.find('a', href=True)
                if not link:
                    continue
                
                # Get product name
                name_elem = item.find(['h2', 'h3', 'h4', '.product-title', '.product-item__title'])
                if not name_elem:
                    name_elem = link
                name = name_elem.get_text(strip=True)
                
                # Get URL
                url = link['href']
                if not url.startswith('http'):
                    base_url = website['url'].split('/collections')[0]
                    url = base_url + url
                
                # Get price
                price_elem = item.find(['span', 'div'], class_=lambda x: x and 'price' in x.lower())
                price = price_elem.get_text(strip=True) if price_elem else None
                
                if name and url:
                    products.append({
                        'name': name,
                        'url': url,
                        'price': price,
                        'id': self.generate_product_id(url, name)
                    })
            except Exception as e:
                continue
        
        return products
    
    def _scrape_woocommerce(self, soup: BeautifulSoup, website: Dict) -> List[Dict]:
        """Parse WooCommerce sites"""
        products = []
        
        # WooCommerce product items
        product_items = soup.select('.product, .type-product')
        
        for item in product_items:
            try:
                link = item.find('a', class_=lambda x: x and 'woocommerce-LoopProduct-link' in str(x))
                if not link:
                    link = item.find('a', href=True)
                if not link:
                    continue
                
                name_elem = item.find('h2', class_='woocommerce-loop-product__title')
                if not name_elem:
                    name_elem = item.find(['h2', 'h3'])
                name = name_elem.get_text(strip=True) if name_elem else link.get_text(strip=True)
                
                url = link['href']
                
                price_elem = item.find('span', class_='price')
                price = price_elem.get_text(strip=True) if price_elem else None
                
                if name and url:
                    products.append({
                        'name': name,
                        'url': url,
                        'price': price,
                        'id': self.generate_product_id(url, name)
                    })
            except Exception as e:
                continue
        
        return products
    
    def scrape_with_playwright(self, website: Dict) -> List[Dict]:
        """Scrape JavaScript-heavy sites using Playwright"""
        products = []
        
        try:
            with sync_playwright() as p:
                # Launch browser with stealth mode if required
                browser = p.chromium.launch(headless=True)
                
                context_options = {
                    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                if website.get('requires_stealth'):
                    # Add stealth settings for anti-bot sites
                    context_options.update({
                        'viewport': {'width': 1920, 'height': 1080},
                        'locale': 'en-US',
                    })
                
                context = browser.new_context(**context_options)
                page = context.new_page()
                
                # Navigate to page
                page.goto(website['url'], wait_until='networkidle', timeout=30000)
                
                # Handle age verification if needed
                if website.get('requires_age_verification'):
                    products = self._handle_age_gate(page, website)
                else:
                    # Wait for products to load
                    time.sleep(3)
                    
                    # Get page content
                    content = page.content()
                    soup = BeautifulSoup(content, 'html.parser')
                    
                    # Parse based on site type
                    if website['type'] == 'wix':
                        products = self._scrape_wix(soup, website)
                    elif website['type'] == 'squarespace':
                        products = self._scrape_squarespace(soup, website)
                    else:
                        # Generic scraping
                        products = self._scrape_generic(soup, website)
                
                browser.close()
        
        except Exception as e:
            print(f"❌ Playwright error for {website['name']}: {e}")
        
        return products
    
    def _handle_age_gate(self, page, website: Dict) -> List[Dict]:
        """Handle age verification popups"""
        try:
            # Look for age verification buttons (common patterns)
            age_buttons = [
                'text="Yes"',
                'text="I am 21+"',
                'text="I am 21 or older"',
                'text="Enter"',
                'text="I\'m 21"',
                'button:has-text("21")',
                'button:has-text("Yes")',
                'input[type="submit"]'
            ]
            
            for selector in age_buttons:
                try:
                    page.click(selector, timeout=2000)
                    print(f"✅ Clicked age verification button")
                    page.wait_for_load_state('networkidle')
                    break
                except:
                    continue
            
            # Wait for content to load
            time.sleep(3)
            
            content = page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            return self._scrape_generic(soup, website)
        
        except Exception as e:
            print(f"❌ Age gate handling failed: {e}")
            return []
    
    def _scrape_wix(self, soup: BeautifulSoup, website: Dict) -> List[Dict]:
        """Parse Wix sites"""
        products = []
        
        # Wix product containers
        product_items = soup.find_all(['li', 'div'], class_=lambda x: x and ('product' in str(x).lower() or 'item' in str(x).lower()))
        
        for item in product_items:
            try:
                link = item.find('a', href=True)
                if not link:
                    continue
                
                # Get product name from various possible locations
                name_elem = item.find(['h2', 'h3', 'h4', 'p'])
                name = name_elem.get_text(strip=True) if name_elem else None
                
                if not name or len(name) < 3:
                    continue
                
                url = link['href']
                if not url.startswith('http'):
                    base_url = website['url'].split('/category')[0]
                    url = base_url + url
                
                # Get price
                price_elem = item.find(['span', 'div', 'p'], string=lambda x: x and '$' in str(x))
                price = price_elem.get_text(strip=True) if price_elem else None
                
                products.append({
                    'name': name,
                    'url': url,
                    'price': price,
                    'id': self.generate_product_id(url, name)
                })
            except Exception as e:
                continue
        
        return products
    
    def _scrape_squarespace(self, soup: BeautifulSoup, website: Dict) -> List[Dict]:
        """Parse Squarespace sites"""
        products = []
        
        # Squarespace product grids
        product_items = soup.find_all(['div', 'article'], class_=lambda x: x and 'product' in str(x).lower())
        
        for item in product_items:
            try:
                link = item.find('a', href=True)
                if not link:
                    continue
                
                # Get product title
                name_elem = item.find(['h1', 'h2', 'h3'], class_=lambda x: x and 'product' in str(x).lower())
                if not name_elem:
                    name_elem = item.find(['h1', 'h2', 'h3'])
                name = name_elem.get_text(strip=True) if name_elem else link.get_text(strip=True)
                
                if not name or len(name) < 3:
                    continue
                
                url = link['href']
                if not url.startswith('http'):
                    base_url = website['url'].split('/shop')[0].split('/s/')[0]
                    url = base_url + url
                
                # Get price
                price_elem = item.find(class_=lambda x: x and 'price' in str(x).lower())
                price = price_elem.get_text(strip=True) if price_elem else None
                
                products.append({
                    'name': name,
                    'url': url,
                    'price': price,
                    'id': self.generate_product_id(url, name)
                })
            except Exception as e:
                continue
        
        return products
    
    def _scrape_generic(self, soup: BeautifulSoup, website: Dict) -> List[Dict]:
        """Generic scraping fallback"""
        products = []
        
        # Look for common product patterns
        for item in soup.find_all(['div', 'article', 'li'], class_=lambda x: x and any(
            keyword in str(x).lower() for keyword in ['product', 'item', 'card']
        )):
            try:
                link = item.find('a', href=True)
                if not link:
                    continue
                
                # Try to find product name
                name_elem = item.find(['h1', 'h2', 'h3', 'h4'])
                name = name_elem.get_text(strip=True) if name_elem else link.get_text(strip=True)
                
                if not name or len(name) < 3:
                    continue
                
                url = link['href']
                if not url.startswith('http'):
                    from urllib.parse import urljoin
                    url = urljoin(website['url'], url)
                
                # Try to find price
                price_elem = item.find(string=lambda x: x and '$' in str(x))
                price = price_elem.strip() if price_elem else None
                
                products.append({
                    'name': name,
                    'url': url,
                    'price': price,
                    'id': self.generate_product_id(url, name)
                })
            except:
                continue
        
        return products


def monitor_website(website: Dict, db: InventoryDatabase, 
                    notifier: TelegramNotifier, scraper: WebsiteScraper) -> Dict:
    """Monitor a single website for new products"""
    print(f"\n🔍 Scanning {website['name']}...")
    
    try:
        # Get existing products
        existing_ids = db.get_existing_products(website['name'])
        
        # Scrape website
        if website.get('use_playwright'):
            products = scraper.scrape_with_playwright(website)
        else:
            products = scraper.scrape_simple_html(website)
        
        print(f"   Found {len(products)} products")
        
        # Find new products
        new_products = []
        for product in products:
            if product['id'] not in existing_ids:
                # Add to database
                db.add_product(
                    website['name'],
                    product['id'],
                    product['name'],
                    product['url'],
                    product.get('price')
                )
                new_products.append(product)
        
        # Record scan
        db.record_scan(website['name'], len(products), len(new_products))
        
        # Notify if new products found
        if new_products:
            print(f"   🆕 {len(new_products)} new products detected!")
            notifier.notify_new_products(website['name'], new_products)
        else:
            print(f"   ✓ No new products")
        
        return {
            'success': True,
            'total': len(products),
            'new': len(new_products)
        }
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        db.record_scan(website['name'], 0, 0, f'error: {str(e)}')
        return {
            'success': False,
            'error': str(e)
        }


def main():
    """Main monitoring function"""
    print("=" * 60)
    print("🤖 Inventory Monitor Bot Starting")
    print(f"⏰ Scan Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Initialize components
    db = InventoryDatabase(DATABASE_PATH)
    notifier = TelegramNotifier(TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)
    scraper = WebsiteScraper()
    
    # Monitor each website
    results = []
    for website in WEBSITES:
        result = monitor_website(website, db, notifier, scraper)
        result['website'] = website['name']
        results.append(result)
        
        # Be respectful - wait between requests
        time.sleep(2)
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Scan Complete - Summary:")
    print("=" * 60)
    
    total_new = sum(r.get('new', 0) for r in results)
    successful = sum(1 for r in results if r.get('success'))
    
    for result in results:
        status = "✅" if result.get('success') else "❌"
        print(f"{status} {result['website']}: ", end="")
        if result.get('success'):
            print(f"{result['total']} products ({result['new']} new)")
        else:
            print(f"Failed - {result.get('error', 'Unknown error')}")
    
    print(f"\n🎯 Total: {total_new} new products across {successful}/{len(WEBSITES)} sites")
    print("=" * 60)


if __name__ == '__main__':
    main()
