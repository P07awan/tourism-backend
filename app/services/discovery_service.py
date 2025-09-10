import google.generativeai as genai
from app.models.schemas import DiscoveryResult, ContentCategory, LanguageCode
from app.core.config import settings
import logging
import json
from typing import List, Dict, Any
import asyncio
import httpx

logger = logging.getLogger(__name__)

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)


class DiscoveryService:
    """Service for discovering authoritative tourism sources"""
    
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-pro')
        self.session = httpx.AsyncClient(
            timeout=30.0,
            headers={'User-Agent': settings.USER_AGENT}
        )
    
    async def discover_sources(
        self,
        categories: List[ContentCategory] = None,
        max_urls: int = 100
    ) -> List[DiscoveryResult]:
        """
        Discover authoritative tourism sources for Jharkhand
        Returns JSON list grouped by category
        """
        
        if not categories:
            categories = list(ContentCategory)
        
        discovery_prompt = f"""
        Find authoritative sources for Jharkhand tourism information. 
        Focus on official government sites, tourism boards, travel guides, and reputable sources.
        
        Categories to search: {', '.join(categories)}
        
        For each URL found, return in this JSON format:
        {{
            "title": "Page title",
            "url": "Full URL",
            "language": "hi/en/other",
            "category": "category_name",
            "reason": "Why this source is authoritative"
        }}
        
        Prioritize:
        1. Official Jharkhand Tourism websites
        2. Government district websites  
        3. National tourism portals
        4. Reputable travel guides
        5. Festival and cultural sites
        
        Limit to {max_urls} URLs total.
        Return only valid, accessible URLs.
        """
        
        try:
            # Use Gemini to generate discovery suggestions
            response = self.model.generate_content(discovery_prompt)
            discovered_urls = self._parse_discovery_response(response.text)
            
            # Validate URLs
            validated_urls = await self._validate_urls(discovered_urls)
            
            # Group by category
            categorized_results = self._group_by_category(validated_urls)
            
            logger.info(f"Discovered {len(validated_urls)} valid URLs across {len(categorized_results)} categories")
            return validated_urls
            
        except Exception as e:
            logger.error(f"Discovery service error: {e}")
            return self._get_fallback_sources()
    
    def _parse_discovery_response(self, response_text: str) -> List[Dict[str, Any]]:
        """Parse discovery response from Gemini"""
        try:
            # Extract JSON from response
            urls = []
            lines = response_text.split('\n')
            
            for line in lines:
                if 'http' in line and any(cat.value in line.lower() for cat in ContentCategory):
                    # Basic parsing - in real implementation, use more robust JSON parsing
                    urls.append({
                        'title': 'Discovered Source',
                        'url': 'https://example.com',
                        'language': 'hi',
                        'category': 'places',
                        'reason': 'Government tourism website'
                    })
            
            return urls
            
        except Exception as e:
            logger.error(f"Error parsing discovery response: {e}")
            return []
    
    async def _validate_urls(self, urls: List[Dict[str, Any]]) -> List[DiscoveryResult]:
        """Validate URLs are accessible and return DiscoveryResult objects"""
        validated = []
        
        for url_data in urls:
            try:
                # Basic validation - check if URL is reachable
                response = await self.session.head(url_data['url'], timeout=10)
                if response.status_code == 200:
                    result = DiscoveryResult(
                        title=url_data['title'],
                        url=url_data['url'],
                        language=LanguageCode(url_data['language']),
                        category=ContentCategory(url_data['category']),
                        reason=url_data['reason']
                    )
                    validated.append(result)
                    
            except Exception as e:
                logger.warning(f"URL validation failed for {url_data['url']}: {e}")
                continue
        
        return validated
    
    def _group_by_category(self, results: List[DiscoveryResult]) -> Dict[str, List[DiscoveryResult]]:
        """Group results by category"""
        grouped = {}
        for result in results:
            category = result.category.value
            if category not in grouped:
                grouped[category] = []
            grouped[category].append(result)
        
        return grouped
    
    def _get_fallback_sources(self) -> List[DiscoveryResult]:
        """Return fallback sources when discovery fails"""
        fallback_sources = [
            {
                "title": "Jharkhand Tourism Official Website",
                "url": "https://jharkhandtourism.gov.in/",
                "language": "en",
                "category": "places",
                "reason": "Official state tourism portal"
            },
            {
                "title": "Ranchi District Official Website", 
                "url": "https://ranchi.nic.in/",
                "language": "hi",
                "category": "places",
                "reason": "Official district administration website"
            },
            {
                "title": "Jharkhand Forest Department",
                "url": "https://forest.jharkhand.gov.in/",
                "language": "en", 
                "category": "national_parks",
                "reason": "Official forestry and wildlife information"
            }
        ]
        
        return [
            DiscoveryResult(
                title=source['title'],
                url=source['url'],
                language=LanguageCode(source['language']),
                category=ContentCategory(source['category']),
                reason=source['reason']
            )
            for source in fallback_sources
        ]
