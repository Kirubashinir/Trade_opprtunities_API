"""Service for collecting market data from various sources."""

import logging
from typing import List, Dict, Optional
import httpx
from duckduckgo_search import DDGS
import asyncio

logger = logging.getLogger(__name__)


class DataCollector:
    """Collects market data for sectors using web search."""
    
    def __init__(self):
        self.timeout = 10
        self.max_results = 5
    
    async def search_sector_news(self, sector: str) -> List[Dict[str, str]]:
        """
        Search for recent news and market data for a sector.
        
        Args:
            sector: Sector name
            
        Returns:
            List of search results with title and summary
        """
        try:
            search_query = f"{sector} sector market opportunities India 2024 2025 trade"
            
            # Using DuckDuckGo for web search (no API key required)
            ddgs = DDGS()
            results = await asyncio.to_thread(
                self._search_ddgs,
                search_query,
                self.max_results
            )
            
            logger.info(f"Found {len(results)} results for {sector}")
            return results
        
        except Exception as e:
            logger.error(f"Error searching for {sector}: {str(e)}")
            return []
    
    def _search_ddgs(self, query: str, max_results: int) -> List[Dict[str, str]]:
        """
        Perform DuckDuckGo search.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of search results
        """
        try:
            ddgs = DDGS()
            results = []
            for result in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": result.get("title", ""),
                    "summary": result.get("body", ""),
                    "link": result.get("href", "")
                })
            return results
        except Exception as e:
            logger.error(f"DuckDuckGo search failed: {str(e)}")
            return []
    
    async def get_sector_overview(self, sector: str) -> Dict[str, str]:
        """
        Get a general overview of the sector.
        
        Args:
            sector: Sector name
            
        Returns:
            Dictionary with sector overview information
        """
        search_query = f"{sector} industry overview India statistics"
        
        try:
            results = await self.search_sector_news(search_query)
            
            if results:
                # Combine results into overview
                summaries = [r["summary"] for r in results[:3]]
                overview = " ".join(summaries)[:500]  # Limit length
                return {
                    "sector": sector,
                    "overview": overview,
                    "source_count": len(results)
                }
            else:
                return {
                    "sector": sector,
                    "overview": f"Unable to retrieve current market data for {sector}",
                    "source_count": 0
                }
        
        except Exception as e:
            logger.error(f"Error getting sector overview: {str(e)}")
            return {
                "sector": sector,
                "overview": f"Error retrieving data: {str(e)}",
                "source_count": 0
            }
    
    async def collect_market_data(self, sector: str) -> Dict:
        """
        Collect comprehensive market data for a sector.
        
        Args:
            sector: Sector name
            
        Returns:
            Dictionary with collected market data
        """
        try:
            news_results = await self.search_sector_news(sector)
            overview = await self.get_sector_overview(sector)
            
            return {
                "sector": sector,
                "news_results": news_results,
                "overview": overview,
                "timestamp": str(asyncio.get_event_loop().time())
            }
        
        except Exception as e:
            logger.error(f"Error collecting market data for {sector}: {str(e)}")
            return {
                "sector": sector,
                "news_results": [],
                "overview": {"sector": sector, "overview": "Error collecting data", "source_count": 0},
                "error": str(e)
            }


# Global data collector instance
data_collector = DataCollector()
