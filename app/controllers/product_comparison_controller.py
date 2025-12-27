"""
Product Comparison Controller
API endpoints for product search and comparison
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging

from app.services.product_comparison_service import product_comparison_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v2/compare", tags=["Product Comparison"])

class SearchQuery(BaseModel):
    query: str
    session_id: Optional[str] = None

class CompareQuery(BaseModel):
    query: str
    session_id: Optional[str] = None

@router.post("/search")
async def search_products(payload: SearchQuery):
    """
    Search for products across Amazon and Flipkart
    
    Args:
        payload: Search query with product name
        
    Returns:
        List of top 6 products from both platforms
    """
    try:
        if not payload.query or not payload.query.strip():
            raise HTTPException(status_code=400, detail="Search query cannot be empty")
        
        logger.info(f"🔍 Product search request: {payload.query}")
        
        result = await product_comparison_service.search_products(payload.query.strip())
        
        if not result['success']:
            return {
                'success': False,
                'message': result.get('message', 'No products found'),
                'products': []
            }
        
        return {
            'success': True,
            'query': payload.query,
            'total_results': result['total_results'],
            'products': result['products'],
            'sources': result['sources'],
            'session_id': payload.session_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in search_products endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to search products: {str(e)}")

@router.post("/compare")
async def compare_products(payload: CompareQuery):
    """
    Compare two products
    
    Args:
        payload: Comparison query (e.g., "iphone 17 vs iphone 16")
        
    Returns:
        Detailed comparison between two products
    """
    try:
        if not payload.query or not payload.query.strip():
            raise HTTPException(status_code=400, detail="Comparison query cannot be empty")
        
        logger.info(f"⚖️ Product comparison request: {payload.query}")
        
        # Check if query contains comparison keywords
        comparison_keywords = ['vs', 'versus', 'vs.', 'compared to', 'compare']
        query_lower = payload.query.lower()
        is_comparison = any(keyword in query_lower for keyword in comparison_keywords)
        
        if not is_comparison:
            # If not a comparison query, treat as regular search
            result = await product_comparison_service.search_products(payload.query.strip())
        else:
            # Perform comparison
            result = await product_comparison_service.compare_products(payload.query.strip())
        
        if not result['success']:
            return {
                'success': False,
                'message': result.get('message', 'Comparison failed'),
                'data': None
            }
        
        return {
            'success': True,
            'query': payload.query,
            'data': result,
            'session_id': payload.session_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in compare_products endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to compare products: {str(e)}")

@router.get("/health")
async def health_check():
    """
    Health check endpoint for comparison service
    """
    return {
        'status': 'healthy',
        'service': 'Product Comparison API',
        'version': '1.0.0'
    }
