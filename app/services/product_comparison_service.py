"""
Product Comparison Service
Handles product comparison logic using scraper and Groq AI
"""
import logging
from typing import List, Dict, Any
import asyncio

from app.services.product_scraper_service import product_scraper_service
from app.services.groq_service import groq_service

logger = logging.getLogger(__name__)

class ProductComparisonService:
    """Service for comparing products from different sources"""
    
    def __init__(self):
        self.scraper = product_scraper_service
        self.groq = groq_service
    
    async def search_products(self, query: str) -> Dict[str, Any]:
        """
        Search for products across Amazon and Flipkart
        
        Args:
            query: Product search query
            
        Returns:
            Dictionary with search results and metadata
        """
        try:
            logger.info(f"🔍 Searching for products: {query}")
            
            # Scrape products from both sources
            products = await self.scraper.scrape_product(query, source="both")
            
            if not products:
                logger.warning(f"⚠️ No products found for: {query}")
                return {
                    'success': False,
                    'message': f'No products found for "{query}". Please try a different search term.',
                    'products': []
                }
            
            # Enhance product data with Groq AI
            enhanced_products = []
            for product in products:
                try:
                    # Create a summary of product data for Groq
                    product_summary = f"""
Product: {product.get('title', 'Unknown')}
Price: {product.get('price', 'N/A')}
Rating: {product.get('rating', 'N/A')}
Source: {product.get('source', 'Unknown')}
                    """
                    
                    # Get AI enhancement (features extraction, etc.)
                    enhanced_data = self.groq.extract_product_info(
                        product_summary,
                        product.get('title', query)
                    )
                    
                    # Merge enhanced data with scraped data
                    merged_product = {**product, **enhanced_data}
                    
                    # Ensure we have key fields
                    if 'features' not in merged_product or not merged_product['features']:
                        merged_product['features'] = self._generate_default_features(merged_product)
                    
                    enhanced_products.append(merged_product)
                    
                except Exception as e:
                    logger.warning(f"⚠️ Could not enhance product data: {e}")
                    # Add default features if enhancement fails
                    product['features'] = self._generate_default_features(product)
                    enhanced_products.append(product)
            
            logger.info(f"✅ Found and enhanced {len(enhanced_products)} products")
            
            return {
                'success': True,
                'query': query,
                'total_results': len(enhanced_products),
                'products': enhanced_products,
                'sources': list(set([p.get('source', 'Unknown') for p in enhanced_products]))
            }
            
        except Exception as e:
            logger.error(f"❌ Error in search_products: {e}")
            return {
                'success': False,
                'message': f'Error searching for products: {str(e)}',
                'products': []
            }
    
    async def compare_products(self, query: str) -> Dict[str, Any]:
        """
        Compare two products (e.g., "iphone 17 vs iphone 16")
        
        Args:
            query: Comparison query (e.g., "product1 vs product2")
            
        Returns:
            Dictionary with comparison results
        """
        try:
            logger.info(f"⚖️ Comparing products: {query}")
            
            # Parse comparison query
            products_to_compare = self._parse_comparison_query(query)
            
            if len(products_to_compare) < 2:
                return {
                    'success': False,
                    'message': 'Please provide two products to compare (e.g., "iPhone 17 vs iPhone 16")',
                    'comparison': None
                }
            
            product1_name, product2_name = products_to_compare[0], products_to_compare[1]
            
            logger.info(f"📊 Comparing: {product1_name} vs {product2_name}")
            
            # Search for both products on Flipkart (as per requirements)
            product1_results = await self.scraper.scrape_product(product1_name, source="flipkart")
            product2_results = await self.scraper.scrape_product(product2_name, source="flipkart")
            
            if not product1_results or not product2_results:
                # Fallback to Amazon if Flipkart doesn't have results
                if not product1_results:
                    logger.info(f"⚠️ Trying Amazon for {product1_name}")
                    product1_results = await self.scraper.scrape_product(product1_name, source="amazon")
                
                if not product2_results:
                    logger.info(f"⚠️ Trying Amazon for {product2_name}")
                    product2_results = await self.scraper.scrape_product(product2_name, source="amazon")
            
            if not product1_results or not product2_results:
                return {
                    'success': False,
                    'message': f'Could not find both products for comparison',
                    'comparison': None
                }
            
            # Get top result for each
            product1_data = product1_results[0]
            product2_data = product2_results[0]
            
            # Enhance with Groq
            product1_enhanced = self.groq.extract_product_info(
                str(product1_data),
                product1_name
            )
            product2_enhanced = self.groq.extract_product_info(
                str(product2_data),
                product2_name
            )
            
            # Merge data
            product1_full = {**product1_data, **product1_enhanced}
            product2_full = {**product2_data, **product2_enhanced}
            
            # Generate comparison using Groq
            comparison_analysis = self.groq.compare_products(product1_full, product2_full)
            
            logger.info(f"✅ Comparison completed successfully")
            
            return {
                'success': True,
                'query': query,
                'product1': product1_full,
                'product2': product2_full,
                'comparison': comparison_analysis,
                'type': 'comparison'
            }
            
        except Exception as e:
            logger.error(f"❌ Error in compare_products: {e}")
            return {
                'success': False,
                'message': f'Error comparing products: {str(e)}',
                'comparison': None
            }
    
    def _parse_comparison_query(self, query: str) -> List[str]:
        """
        Parse comparison query to extract product names
        
        Args:
            query: Comparison query (e.g., "iphone 17 vs iphone 16")
            
        Returns:
            List of product names to compare
        """
        # Common comparison keywords
        comparison_keywords = ['vs', 'versus', 'vs.', 'compared to', 'compare']
        
        query_lower = query.lower()
        
        # Find the comparison keyword
        for keyword in comparison_keywords:
            if keyword in query_lower:
                parts = query.lower().split(keyword)
                if len(parts) >= 2:
                    return [parts[0].strip(), parts[1].strip()]
        
        # If no comparison keyword found, return empty list
        return []
    
    def _generate_default_features(self, product: Dict[str, Any]) -> List[str]:
        """Generate default features based on available product data"""
        features = []
        
        if product.get('rating'):
            features.append(f"Rated {product['rating']} stars")
        
        if product.get('reviews_count'):
            features.append(f"{product['reviews_count']} customer reviews")
        
        if product.get('source'):
            features.append(f"Available on {product['source']}")
        
        # Add generic features
        features.extend([
            "Fast delivery available",
            "Secure payment options",
            "Authentic product guarantee"
        ])
        
        return features[:6]  # Return max 6 features

# Create singleton instance
product_comparison_service = ProductComparisonService()
