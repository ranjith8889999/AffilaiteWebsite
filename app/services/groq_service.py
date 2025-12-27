"""
Common Groq API Service
Centralized service for all Groq API interactions across the application
"""
import logging
import os
from typing import List, Dict, Any, Optional
from groq import Groq

logger = logging.getLogger(__name__)

class GroqService:
    """Centralized service for Groq API operations"""
    
    
    def __init__(self):
        """Initialize Groq client with API key"""
        self.api_key = os.environ.get("GROQ_API_KEY")
        self.client = Groq(api_key=self.api_key)
        self.default_model = "llama-3.1-8b-instant"
        logger.info("✅ Groq Service initialized successfully")
    
    def generate_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 1.0,
        max_tokens: int = 1024,
        stream: bool = False
    ) -> str:
        """
        Generate a completion using Groq API
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Model to use (defaults to llama-3.1-8b-instant)
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
            stream: Whether to stream the response
            
        Returns:
            Generated text response
        """
        try:
            model_to_use = model or self.default_model
            
            if stream:
                # Streaming response
                completion = self.client.chat.completions.create(
                    model=model_to_use,
                    messages=messages,
                    temperature=temperature,
                    max_completion_tokens=max_tokens,
                    stream=True
                )
                
                full_response = ""
                for chunk in completion:
                    content = chunk.choices[0].delta.content or ""
                    full_response += content
                
                return full_response
            else:
                # Non-streaming response
                completion = self.client.chat.completions.create(
                    model=model_to_use,
                    messages=messages,
                    temperature=temperature,
                    max_completion_tokens=max_tokens,
                    stream=False
                )
                
                return completion.choices[0].message.content
                
        except Exception as e:
            logger.error(f"❌ Error in Groq API completion: {e}")
            raise
    
    def extract_product_info(self, raw_data: str, product_name: str) -> Dict[str, Any]:
        """
        Use Groq to extract and structure product information from raw scraped data
        
        Args:
            raw_data: Raw scraped HTML or text data
            product_name: Name of the product being analyzed
            
        Returns:
            Structured product information dictionary
        """
        try:
            prompt = f"""Extract product information from the following data for "{product_name}".
Return a JSON object with these fields (if found):
- title: Product title
- price: Current price (number only, no currency symbol)
- original_price: Original price if discounted
- discount: Discount percentage
- rating: Product rating
- reviews_count: Number of reviews
- image_url: Product image URL
- features: List of key features (max 6)
- description: Brief product description
- availability: Stock availability status

Raw data:
{raw_data[:3000]}

Return ONLY valid JSON, no additional text."""

            messages = [
                {"role": "system", "content": "You are a product data extraction expert. Extract accurate product information and return only valid JSON."},
                {"role": "user", "content": prompt}
            ]
            
            response = self.generate_completion(messages, temperature=0.3, max_tokens=1500)
            
            # Try to parse as JSON
            import json
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                # If not valid JSON, try to extract JSON from response
                import re
                json_match = re.search(r'\{.*\}', response, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                else:
                    logger.error(f"Could not extract JSON from response: {response[:200]}")
                    return {}
                    
        except Exception as e:
            logger.error(f"❌ Error extracting product info with Groq: {e}")
            return {}
    
    def compare_products(self, product1_data: Dict, product2_data: Dict) -> Dict[str, Any]:
        """
        Use Groq to generate intelligent product comparison
        
        Args:
            product1_data: First product's data
            product2_data: Second product's data
            
        Returns:
            Comparison analysis with recommendations
        """
        try:
            import json
            
            prompt = f"""Compare these two products and provide detailed analysis:

Product 1:
{json.dumps(product1_data, indent=2)}

Product 2:
{json.dumps(product2_data, indent=2)}

Provide a comparison with:
1. Price comparison and value assessment
2. Feature comparison (which has better features)
3. Rating comparison
4. Pros and cons for each
5. Clear recommendation with reasoning

Return as JSON with structure:
{{
    "price_winner": "product1" or "product2",
    "feature_winner": "product1" or "product2",
    "rating_winner": "product1" or "product2",
    "overall_winner": "product1" or "product2",
    "recommendation": "detailed recommendation text",
    "product1_pros": ["pro1", "pro2"],
    "product1_cons": ["con1", "con2"],
    "product2_pros": ["pro1", "pro2"],
    "product2_cons": ["con1", "con2"]
}}"""

            messages = [
                {"role": "system", "content": "You are a product comparison expert. Analyze products objectively and provide helpful recommendations."},
                {"role": "user", "content": prompt}
            ]
            
            response = self.generate_completion(messages, temperature=0.5, max_tokens=2000)
            
            # Parse JSON response
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{.*\}', response, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                else:
                    return {"error": "Could not parse comparison"}
                    
        except Exception as e:
            logger.error(f"❌ Error comparing products with Groq: {e}")
            return {"error": str(e)}

# Create singleton instance
groq_service = GroqService()
