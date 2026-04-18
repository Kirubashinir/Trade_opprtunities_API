"""Service for AI-powered market analysis using Google Gemini API."""

import logging
from typing import Dict, Optional
import google.generativeai as genai
from app.config import settings
import asyncio

logger = logging.getLogger(__name__)


class AIAnalyzer:
    """Analyzes market data using Google Gemini API."""
    
    def __init__(self):
        """Initialize Gemini API."""
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            logger.info("Gemini API initialized")
        else:
            logger.warning("Gemini API key not provided. Some features will be limited.")
    
    async def analyze_market_data(
        self,
        sector: str,
        market_data: Dict,
        depth: str = "detailed"
    ) -> str:
        """
        Analyze market data and generate insights.
        
        Args:
            sector: Sector name
            market_data: Market data collected from web sources
            depth: Analysis depth ('brief' or 'detailed')
            
        Returns:
            Markdown formatted analysis report
        """
        try:
            # Prepare prompt
            prompt = self._prepare_analysis_prompt(sector, market_data, depth)
            
            # Get analysis from Gemini
            analysis = await asyncio.to_thread(
                self._get_gemini_analysis,
                prompt
            )
            
            return analysis
        
        except Exception as e:
            logger.error(f"Error analyzing market data: {str(e)}")
            return self._generate_fallback_report(sector, market_data)
    
    def _prepare_analysis_prompt(self, sector: str, market_data: Dict, depth: str) -> str:
        """
        Prepare the prompt for Gemini API.
        
        Args:
            sector: Sector name
            market_data: Market data
            depth: Analysis depth
            
        Returns:
            Formatted prompt
        """
        news_summary = ""
        if market_data.get("news_results"):
            news_items = market_data["news_results"][:3]
            news_summary = "\n".join([
                f"- {item['title']}: {item['summary'][:200]}"
                for item in news_items
            ])
        
        overview = market_data.get("overview", {}).get("overview", "")
        
        if depth == "brief":
            prompt = f"""
Analyze the {sector} sector in India and provide a BRIEF (300-400 words) market analysis report.

Current Market Overview:
{overview}

Recent News:
{news_summary}

Please provide:
1. Current Market Status (2-3 sentences)
2. Key Opportunities (3-4 bullet points)
3. Challenges (2-3 bullet points)
4. Recommendations (2-3 action items)

Format as markdown.
"""
        else:  # detailed
            prompt = f"""
Analyze the {sector} sector in India and provide a DETAILED market analysis report for trade opportunities.

Current Market Overview:
{overview}

Recent News and Market Data:
{news_summary}

Please provide a comprehensive markdown report including:

1. **Executive Summary** (100-150 words)
2. **Market Overview** (150-200 words)
   - Current size and growth trends
   - Key market dynamics
3. **Current Opportunities** (200-250 words)
   - Export opportunities
   - Import opportunities
   - Trade partnerships
4. **Market Challenges** (100-150 words)
   - Regulatory issues
   - Competition
   - Logistics
5. **Key Players & Competitors** (100-150 words)
6. **Recommendations** (150-200 words)
   - Strategic actions
   - Risk mitigation
   - Growth strategies
7. **Conclusion** (50-100 words)

Make sure the analysis is practical and actionable.
Format as well-structured markdown.
"""
        
        return prompt
    
    def _get_gemini_analysis(self, prompt: str) -> str:
        """
        Get analysis from Gemini API.
        
        Args:
            prompt: Analysis prompt
            
        Returns:
            Analysis response
        """
        try:
            model = genai.GenerativeModel(settings.GEMINI_MODEL)
            response = model.generate_content(prompt)
            
            if response.text:
                logger.info("Successfully generated analysis from Gemini")
                return response.text
            else:
                logger.warning("Gemini returned empty response")
                return "Unable to generate analysis"
        
        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            raise
    
    def _generate_fallback_report(self, sector: str, market_data: Dict) -> str:
        """
        Generate a fallback report if Gemini API fails.
        
        Args:
            sector: Sector name
            market_data: Market data
            
        Returns:
            Fallback markdown report
        """
        news_summary = ""
        if market_data.get("news_results"):
            news_items = market_data["news_results"][:3]
            news_summary = "\n".join([
                f"- **{item['title']}**: {item['summary'][:150]}..."
                for item in news_items
            ])
        
        overview = market_data.get("overview", {}).get("overview", "")
        
        report = f"""# Trade Opportunities Analysis: {sector.title()} Sector

## Market Overview
{overview}

## Recent Market Developments
{news_summary if news_summary else "- No recent data available"}

## General Opportunities
1. Market expansion for international suppliers
2. Growing demand for specialized products
3. Emerging export potential
4. Partnership opportunities with local enterprises

## Key Considerations
1. Regulatory compliance requirements
2. Market competition and saturation levels
3. Logistics and supply chain infrastructure
4. Currency and payment considerations

## Recommendations
- Conduct detailed market research specific to your product/service
- Identify key players and potential partners
- Understand local regulations and trade requirements
- Plan logistics and distribution channels

---

*Report generated on: {market_data.get('timestamp', 'Unknown')}*
*Note: This is a basic analysis. Please use Gemini API key for detailed AI-powered insights.*
"""
        
        return report


# Global AI analyzer instance
ai_analyzer = AIAnalyzer()
