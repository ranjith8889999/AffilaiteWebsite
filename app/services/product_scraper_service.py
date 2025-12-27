"""
Product Scraper Service
Scrapes product information from Amazon and Flipkart using Playwright (with stealth) and Selenium as fallback
"""
import logging
import asyncio
from typing import Dict, List, Any, Optional
import re
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

class ProductScraperService:
    """Service to scrape product data from e-commerce websites"""
    
    def __init__(self):
        self.playwright_available = False
        self.selenium_available = False
        self._check_dependencies()
        
    def _check_dependencies(self):
        """Check which scraping libraries are available"""
        try:
            import playwright
            self.playwright_available = True
            logger.info("✅ Playwright is available")
        except ImportError:
            logger.warning("⚠️ Playwright not available")
        
        try:
            import selenium
            self.selenium_available = True
            logger.info("✅ Selenium is available")
        except ImportError:
            logger.warning("⚠️ Selenium not available")
    
    async def scrape_product(self, product_name: str, source: str = "both") -> List[Dict[str, Any]]:
        """
        Scrape product information from specified source(s)
        
        Args:
            product_name: Product to search for
            source: "amazon", "flipkart", or "both"
            
        Returns:
            List of product data dictionaries
        """
        results = []
        
        try:
            if source in ["amazon", "both"]:
                logger.info(f"🔍 Scraping Amazon for: {product_name}")
                amazon_results = await self._scrape_amazon(product_name)
                results.extend(amazon_results)
            
            if source in ["flipkart", "both"]:
                logger.info(f"🔍 Scraping Flipkart for: {product_name}")
                flipkart_results = await self._scrape_flipkart(product_name)
                results.extend(flipkart_results)
            
            logger.info(f"✅ Total products scraped: {len(results)}")
            return results[:12]  # Return top 12 results
            
        except Exception as e:
            logger.error(f"❌ Error in scrape_product: {e}")
            return []
    
    async def _scrape_amazon(self, product_name: str) -> List[Dict[str, Any]]:
        """Scrape Amazon for product information"""
        try:
            # Try Playwright first
            if self.playwright_available:
                logger.info("🎭 Attempting Playwright for Amazon scraping")
                results = await self._scrape_amazon_playwright(product_name)
                if results:
                    logger.info(f"✅ Playwright successfully scraped {len(results)} products from Amazon")
                    return results
                logger.warning("⚠️ Playwright returned no results, trying Selenium fallback...")
            
            # Fallback to Selenium
            if self.selenium_available:
                logger.info("🌐 Using Selenium for Amazon scraping")
                results = await self._scrape_amazon_selenium(product_name)
                if results:
                    logger.info(f"✅ Selenium successfully scraped {len(results)} products from Amazon")
                return results
            
            logger.warning("⚠️ No scraping libraries available for Amazon")
            return []
            
        except Exception as e:
            logger.error(f"❌ Error scraping Amazon: {e}")
            return []
    
    async def _scrape_flipkart(self, product_name: str) -> List[Dict[str, Any]]:
        """Scrape Flipkart for product information"""
        try:
            # Try Playwright first
            if self.playwright_available:
                logger.info("🎭 Attempting Playwright for Flipkart scraping")
                results = await self._scrape_flipkart_playwright(product_name)
                if results:
                    logger.info(f"✅ Playwright successfully scraped {len(results)} products from Flipkart")
                    return results
                logger.warning("⚠️ Playwright returned no results, trying Selenium fallback...")
            
            # Fallback to Selenium
            if self.selenium_available:
                logger.info("🌐 Using Selenium for Flipkart scraping")
                results = await self._scrape_flipkart_selenium(product_name)
                if results:
                    logger.info(f"✅ Selenium successfully scraped {len(results)} products from Flipkart")
                return results
            
            logger.warning("⚠️ No scraping libraries available for Flipkart")
            return []
            
        except Exception as e:
            logger.error(f"❌ Error scraping Flipkart: {e}")
            return []
    
    async def _scrape_amazon_playwright(self, product_name: str) -> List[Dict[str, Any]]:
        """Scrape Amazon using Playwright with stealth"""
        browser = None
        try:
            from playwright.async_api import async_playwright
            import asyncio
            
            async with async_playwright() as p:
                # Launch browser with stealth settings
                browser = await p.chromium.launch(
                    headless=True,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox',
                        '--disable-dev-shm-usage'
                    ]
                )
                
                context = await browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    viewport={'width': 1920, 'height': 1080}
                )
                
                page = await context.new_page()
                
                # Navigate to Amazon search
                search_query = product_name.replace(' ', '+')
                url = f"https://www.amazon.in/s?k={search_query}"
                
                # Add timeout wrapper for the entire page load
                try:
                    await asyncio.wait_for(
                        page.goto(url, wait_until='domcontentloaded', timeout=20000),
                        timeout=25.0
                    )
                    await page.wait_for_timeout(2000)  # Wait for dynamic content
                except asyncio.TimeoutError:
                    logger.warning("⚠️ Amazon page load timed out, triggering Selenium fallback")
                    await browser.close()
                    return []
                
                # Extract product data
                products = []
                product_cards = await page.query_selector_all('[data-component-type="s-search-result"]')
                
                for card in product_cards[:6]:
                    try:
                        product_data = {
                            'source': 'Amazon',
                            'scraper_method': 'Playwright'
                        }
                        
                        # Title
                        title_elem = await card.query_selector('h2 a span')
                        if title_elem:
                            product_data['title'] = await title_elem.inner_text()
                        
                        # Price
                        price_elem = await card.query_selector('.a-price-whole')
                        if price_elem:
                            price_text = await price_elem.inner_text()
                            product_data['price'] = self._extract_price(price_text)
                        
                        # Rating
                        rating_elem = await card.query_selector('.a-icon-star-small span')
                        if rating_elem:
                            rating_text = await rating_elem.get_attribute('aria-label')
                            if rating_text:
                                product_data['rating'] = self._extract_rating(rating_text)
                        
                        # Reviews count
                        reviews_elem = await card.query_selector('[aria-label*="ratings"]')
                        if reviews_elem:
                            reviews_text = await reviews_elem.get_attribute('aria-label')
                            if reviews_text:
                                product_data['reviews_count'] = self._extract_reviews_count(reviews_text)
                        
                        # Image
                        img_elem = await card.query_selector('img.s-image')
                        if img_elem:
                            product_data['image_url'] = await img_elem.get_attribute('src')
                        
                        # Product link
                        link_elem = await card.query_selector('h2 a')
                        if link_elem:
                            href = await link_elem.get_attribute('href')
                            product_data['product_url'] = f"https://www.amazon.in{href}" if href else ""
                        
                        if 'title' in product_data and 'price' in product_data:
                            products.append(product_data)
                            
                    except Exception as e:
                        logger.debug(f"Error extracting product card: {e}")
                        continue
                
                await browser.close()
                return products
                
        except asyncio.TimeoutError:
            logger.warning("⚠️ Playwright Amazon timeout - falling back to Selenium")
            if browser:
                try:
                    await browser.close()
                except:
                    pass
            return []
        except Exception as e:
            logger.error(f"❌ Playwright Amazon scraping error: {e}")
            if browser:
                try:
                    await browser.close()
                except:
                    pass
            return []  # Return empty list to trigger Selenium fallback
    
    async def _scrape_flipkart_playwright(self, product_name: str) -> List[Dict[str, Any]]:
        """Scrape Flipkart using Playwright with stealth"""
        browser = None
        try:
            from playwright.async_api import async_playwright
            import asyncio
            
            async with async_playwright() as p:
                browser = await p.chromium.launch(
                    headless=True,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox',
                        '--disable-dev-shm-usage'
                    ]
                )
                
                context = await browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    viewport={'width': 1920, 'height': 1080}
                )
                
                page = await context.new_page()
                
                # Navigate to Flipkart search
                search_query = product_name.replace(' ', '%20')
                url = f"https://www.flipkart.com/search?q={search_query}"
                
                # Add timeout wrapper for the entire page load
                try:
                    await asyncio.wait_for(
                        page.goto(url, wait_until='domcontentloaded', timeout=20000),
                        timeout=25.0
                    )
                    await page.wait_for_timeout(2000)
                except asyncio.TimeoutError:
                    logger.warning("⚠️ Flipkart page load timed out, triggering Selenium fallback")
                    await browser.close()
                    return []
                
                # Extract product data
                products = []
                
                # Try multiple selectors for Flipkart's varying layout
                product_cards = await page.query_selector_all('[data-id], ._1AtVbE')
                
                for card in product_cards[:6]:
                    try:
                        product_data = {
                            'source': 'Flipkart',
                            'scraper_method': 'Playwright'
                        }
                        
                        # Title
                        title_elem = await card.query_selector('._4rR01T, .s1Q9rs, ._2B_pmu')
                        if title_elem:
                            product_data['title'] = await title_elem.inner_text()
                        
                        # Price
                        price_elem = await card.query_selector('._30jeq3, ._1_16_s')
                        if price_elem:
                            price_text = await price_elem.inner_text()
                            product_data['price'] = self._extract_price(price_text)
                        
                        # Rating
                        rating_elem = await card.query_selector('._3LWZlK, ._3LWZlK')
                        if rating_elem:
                            rating_text = await rating_elem.inner_text()
                            product_data['rating'] = self._extract_rating(rating_text)
                        
                        # Reviews count
                        reviews_elem = await card.query_selector('._2_R_DZ span span')
                        if reviews_elem:
                            reviews_text = await reviews_elem.inner_text()
                            product_data['reviews_count'] = self._extract_reviews_count(reviews_text)
                        
                        # Image - prioritize product images with 'rukminim' in URL
                        img_elements = await card.query_selector_all('img')
                        for img_elem in img_elements:
                            src = await img_elem.get_attribute('src') or await img_elem.get_attribute('data-src')
                            # Flipkart product images are hosted on rukminim CDN
                            if src and 'rukminim' in src.lower():
                                product_data['image_url'] = src
                                logger.debug(f"✓ Found product image via Playwright")
                                break
                        
                        # Fallback: try the old selector if no rukminim image found
                        if 'image_url' not in product_data:
                            img_elem = await card.query_selector('img._396cs4')
                            if img_elem:
                                src = await img_elem.get_attribute('src')
                                if src and 'rukminim' in src.lower():
                                    product_data['image_url'] = src
                        
                        # Product link
                        link_elem = await card.query_selector('a._1fQZEK, a._2rpwqI')
                        if link_elem:
                            href = await link_elem.get_attribute('href')
                            product_data['product_url'] = f"https://www.flipkart.com{href}" if href else ""
                        
                        if 'title' in product_data and 'price' in product_data:
                            products.append(product_data)
                            
                    except Exception as e:
                        logger.debug(f"Error extracting Flipkart product card: {e}")
                        continue
                
                await browser.close()
                return products
                
        except asyncio.TimeoutError:
            logger.warning("⚠️ Playwright Flipkart timeout - falling back to Selenium")
            if browser:
                try:
                    await browser.close()
                except:
                    pass
            return []
        except Exception as e:
            logger.error(f"❌ Playwright Flipkart scraping error: {e}")
            if browser:
                try:
                    await browser.close()
                except:
                    pass
            return []  # Return empty list to trigger Selenium fallback
    
    async def _scrape_amazon_selenium(self, product_name: str) -> List[Dict[str, Any]]:
        """Scrape Amazon using Selenium as fallback"""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            # Setup Chrome options
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            driver = webdriver.Chrome(options=options)
            
            try:
                search_query = product_name.replace(' ', '+')
                url = f"https://www.amazon.in/s?k={search_query}"
                
                driver.get(url)
                
                # Wait for products to load with multiple selector attempts
                import time
                time.sleep(2)  # Initial wait for page load
                
                try:
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, '[data-component-type="s-search-result"]'))
                    )
                except Exception as e:
                    logger.warning(f"Primary selector wait failed: {e}, trying alternative selectors")
                    time.sleep(2)  # Additional wait
                
                products = []
                # Try multiple selectors for product cards
                product_cards = driver.find_elements(By.CSS_SELECTOR, '[data-component-type="s-search-result"]')
                if not product_cards:
                    logger.warning("No products found with primary selector, trying fallback")
                    product_cards = driver.find_elements(By.CSS_SELECTOR, 'div[data-asin]:not([data-asin=""])')
                
                logger.info(f"Found {len(product_cards)} Amazon product cards")
                
                for i, card in enumerate(product_cards[:6], 1):
                    try:
                        product_data = {
                            'source': 'Amazon',
                            'scraper_method': 'Selenium'
                        }
                        
                        logger.debug(f"Processing Amazon product card {i}")
                        
                        # Title - Multiple selector fallbacks
                        try:
                            title_selectors = [
                                'h2 a span',
                                'h2 span',
                                '.a-size-medium.a-color-base.a-text-normal',
                                '.a-size-base-plus.a-color-base.a-text-normal'
                            ]
                            for selector in title_selectors:
                                try:
                                    title_elem = card.find_element(By.CSS_SELECTOR, selector)
                                    if title_elem and title_elem.text.strip():
                                        product_data['title'] = title_elem.text.strip()
                                        logger.debug(f"✓ Title found with selector: {selector}")
                                        break
                                except:
                                    continue
                        except Exception as e:
                            logger.warning(f"⚠️ Amazon title extraction failed for card {i}: {e}")
                        
                        # Price - Multiple selector fallbacks
                        try:
                            price_selectors = [
                                '.a-price-whole',
                                '.a-price .a-offscreen',
                                'span.a-price-whole'
                            ]
                            for selector in price_selectors:
                                try:
                                    price_elem = card.find_element(By.CSS_SELECTOR, selector)
                                    if price_elem:
                                        price_text = price_elem.text or price_elem.get_attribute('textContent')
                                        if price_text:
                                            extracted_price = self._extract_price(price_text)
                                            if extracted_price:
                                                product_data['price'] = extracted_price
                                                logger.debug(f"✓ Price found: {extracted_price} (selector: {selector})")
                                                break
                                except:
                                    continue
                        except Exception as e:
                            logger.warning(f"⚠️ Amazon price extraction failed for card {i}: {e}")
                        
                        # Rating
                        try:
                            rating_selectors = [
                                '.a-icon-star-small span.a-icon-alt',
                                'i.a-icon-star-small span',
                                '.a-icon-alt'
                            ]
                            for selector in rating_selectors:
                                try:
                                    rating_elem = card.find_element(By.CSS_SELECTOR, selector)
                                    rating_text = rating_elem.get_attribute('aria-label') or rating_elem.text
                                    if rating_text:
                                        rating = self._extract_rating(rating_text)
                                        if rating:
                                            product_data['rating'] = rating
                                            logger.debug(f"✓ Rating found: {rating}")
                                            break
                                except:
                                    continue
                        except Exception as e:
                            logger.debug(f"Rating not found for card {i}: {e}")
                        
                        # Image
                        try:
                            img_selectors = ['img.s-image', 'img[data-image-latency]', '.s-image']
                            for selector in img_selectors:
                                try:
                                    img_elem = card.find_element(By.CSS_SELECTOR, selector)
                                    img_url = img_elem.get_attribute('src') or img_elem.get_attribute('data-src')
                                    if img_url:
                                        product_data['image_url'] = img_url
                                        logger.debug(f"✓ Image found")
                                        break
                                except:
                                    continue
                        except Exception as e:
                            logger.debug(f"Image not found for card {i}: {e}")
                        
                        # Product link
                        try:
                            link_selectors = ['h2 a', 'a.a-link-normal.s-no-outline']
                            for selector in link_selectors:
                                try:
                                    link_elem = card.find_element(By.CSS_SELECTOR, selector)
                                    href = link_elem.get_attribute('href')
                                    if href:
                                        product_data['product_url'] = href
                                        logger.debug(f"✓ Product link found")
                                        break
                                except:
                                    continue
                        except Exception as e:
                            logger.debug(f"Product link not found for card {i}: {e}")
                        
                        # Only add product if we have both title and price
                        if 'title' in product_data and 'price' in product_data:
                            products.append(product_data)
                            logger.info(f"✅ Successfully scraped Amazon product {i}: {product_data.get('title', '')[:50]}...")
                        else:
                            missing = []
                            if 'title' not in product_data:
                                missing.append('title')
                            if 'price' not in product_data:
                                missing.append('price')
                            logger.warning(f"⚠️ Skipping Amazon product {i} - missing: {', '.join(missing)}")
                            
                    except Exception as e:
                        logger.error(f"❌ Error extracting Amazon product card {i}: {e}")
                        continue
                
                return products
                
            finally:
                driver.quit()
                
        except Exception as e:
            logger.error(f"❌ Selenium Amazon scraping error: {e}")
            return []
    
    async def _scrape_flipkart_selenium(self, product_name: str) -> List[Dict[str, Any]]:
        """Scrape Flipkart using Selenium as fallback with dynamic selector detection"""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            driver = webdriver.Chrome(options=options)
            
            try:
                search_query = product_name.replace(' ', '%20')
                url = f"https://www.flipkart.com/search?q={search_query}"
                
                driver.get(url)
                
                # Wait for products to load
                import time
                time.sleep(4)  # Give more time for Flipkart to load
                
                products = []
                
                # Use XPath and generic selectors to find products more reliably
                # Try to find any links that might be products
                product_links = driver.find_elements(By.XPATH, "//a[contains(@href, '/p/') or contains(@href, '/dp/')]")
                
                logger.info(f"Found {len(product_links)} potential Flipkart product links")
                
                # Process unique products by getting their parent containers
                processed_urls = set()
                
                for link in product_links[:20]:  # Check more links
                    try:
                        href = link.get_attribute('href')
                        if not href or href in processed_urls:
                            continue
                        
                        processed_urls.add(href)
                        
                        # Get the parent container (usually 2-3 levels up)
                        card = link
                        for _ in range(3):
                            try:
                                card = card.find_element(By.XPATH, '..')
                            except:
                                break
                        
                        product_data = {
                            'source': 'Flipkart',
                            'scraper_method': 'Selenium',
                            'product_url': href
                        }
                        
                        # Extract title from the link or nearby elements
                        try:
                            # Try to get title from link text first
                            title = link.text.strip()
                            if not title or len(title) < 5:
                                # Try aria-label
                                title = link.get_attribute('aria-label')
                            if not title or len(title) < 5:
                                # Try title attribute
                                title = link.get_attribute('title')
                            if not title or len(title) < 5:
                                # Try to find any text element inside the card
                                text_elements = card.find_elements(By.XPATH, ".//div[string-length(normalize-space(text())) > 10]")
                                for elem in text_elements[:3]:
                                    potential_title = elem.text.strip()
                                    if potential_title and len(potential_title) > 10:
                                        title = potential_title
                                        break
                            
                            if title and len(title) > 5:
                                product_data['title'] = title
                                logger.debug(f"✓ Found title: {title[:50]}")
                        except Exception as e:
                            logger.debug(f"Title extraction failed: {e}")
                        
                        # Extract price - look for rupee symbol
                        try:
                            # Find all text in the card
                            all_text = card.text
                            if '₹' in all_text:
                                # Extract price using regex
                                import re
                                price_patterns = [
                                    r'₹\s*([\d,]+)',
                                    r'Rs\.?\s*([\d,]+)',
                                    r'INR\s*([\d,]+)'
                                ]
                                for pattern in price_patterns:
                                    matches = re.findall(pattern, all_text)
                                    if matches:
                                        # Get the first price found
                                        price_str = matches[0].replace(',', '')
                                        try:
                                            price = float(price_str)
                                            if 100 < price < 10000000:  # Reasonable price range
                                                product_data['price'] = price
                                                logger.debug(f"✓ Found price: {price}")
                                                break
                                        except:
                                            pass
                        except Exception as e:
                            logger.debug(f"Price extraction failed: {e}")
                        
                        # Extract rating
                        try:
                            rating_elements = card.find_elements(By.XPATH, ".//*[contains(text(), '★') or contains(@class, 'star')]")
                            for elem in rating_elements:
                                text = elem.text or elem.get_attribute('textContent')
                                if text:
                                    rating = self._extract_rating(text)
                                    if rating:
                                        product_data['rating'] = rating
                                        logger.debug(f"✓ Found rating: {rating}")
                                        break
                        except Exception as e:
                            logger.debug(f"Rating extraction failed: {e}")
                        
                        # Extract image
                        try:
                            imgs = card.find_elements(By.TAG_NAME, 'img')
                            for img in imgs:
                                src = img.get_attribute('src') or img.get_attribute('data-src')
                                # Filter: Must be a Flipkart CDN URL and should contain 'rukminim' (product images)
                                # Avoid icon/badge images which are usually small or in different CDN paths
                                if src and 'rukminim' in src.lower():
                                    product_data['image_url'] = src
                                    logger.debug(f"✓ Found product image: {src[:60]}")
                                    break
                                # Fallback: if no rukminim image, accept any flipkart image that's not too small
                                elif src and 'flipkart' in src.lower() and not any(x in src.lower() for x in ['icon', 'badge', 'logo', 'fa-']):
                                    # Check image dimensions if possible
                                    try:
                                        width = img.get_attribute('width')
                                        height = img.get_attribute('height')
                                        if width and height:
                                            if int(width) > 100 and int(height) > 100:
                                                product_data['image_url'] = src
                                                logger.debug(f"✓ Found fallback image: {src[:60]}")
                                                break
                                    except:
                                        pass
                        except Exception as e:
                            logger.debug(f"Image extraction failed: {e}")
                        
                        # Only add product if we have both title and price
                        if 'title' in product_data and 'price' in product_data:
                            products.append(product_data)
                            logger.info(f"✅ Successfully scraped Flipkart product: {product_data.get('title', '')[:50]}...")
                            
                            if len(products) >= 6:
                                break
                        
                    except Exception as e:
                        logger.debug(f"Error processing product link: {e}")
                        continue
                
                logger.info(f"Total Flipkart products successfully scraped: {len(products)}")
                return products
                
            finally:
                driver.quit()
                
        except Exception as e:
            logger.error(f"❌ Selenium Flipkart scraping error: {e}")
            return []
    
    def _extract_price(self, price_text: str) -> Optional[float]:
        """Extract numeric price from text"""
        try:
            # Remove currency symbols and commas
            price_clean = re.sub(r'[₹$,]', '', price_text)
            # Extract first number
            match = re.search(r'[\d,]+\.?\d*', price_clean)
            if match:
                return float(match.group().replace(',', ''))
        except:
            pass
        return None
    
    def _extract_rating(self, rating_text: str) -> Optional[float]:
        """Extract numeric rating from text"""
        try:
            match = re.search(r'(\d+\.?\d*)', rating_text)
            if match:
                return float(match.group(1))
        except:
            pass
        return None
    
    def _extract_reviews_count(self, reviews_text: str) -> Optional[int]:
        """Extract reviews count from text"""
        try:
            # Remove commas and extract number
            clean_text = reviews_text.replace(',', '')
            match = re.search(r'(\d+)', clean_text)
            if match:
                return int(match.group(1))
        except:
            pass
        return None

# Create singleton instance
product_scraper_service = ProductScraperService()
