"""EXA search tool wrapper for market insights and research."""

from datetime import datetime
from typing import Dict, List, Optional

from agno.tools.toolkit import Toolkit
from exa_py import Exa

from src.config.settings import get_settings
from src.schemas.models import Provenance, ToolResponse
from src.utils.logging import get_logger, log_tool_call, log_tool_result

logger = get_logger(__name__)


class ExaTool(Toolkit):
    """
    Tool for searching market insights and research using EXA API.
    """

    def __init__(self):
        """Initialize EXA tool with API configuration."""
        settings = get_settings()
        self.api_key = settings.exa_api_key

        # Initialize Exa client if API key is available
        if self.api_key and self.api_key != "your_exa_api_key_here":
            self.exa = Exa(api_key=self.api_key)
        else:
            self.exa = None
            logger.warning("EXA API key not configured, will use mock data")

        # Define tools list for Toolkit
        tools = [
            self.search_market_insights,
        ]

        super().__init__(
            name="ExaTool",
            tools=tools,
            instructions="Tool for searching market insights and research documents using EXA API",
        )

    async def search_market_insights(
        self, query: str, region: Optional[str] = None, max_results: int = 10
    ) -> ToolResponse:
        """
        Search for market insights and research.

        Args:
            query: Search query
            region: Optional region filter
            max_results: Maximum number of results

        Returns:
            ToolResponse with search results
        """
        context = log_tool_call(
            "exa_search",
            {"query": query, "region": region, "max_results": max_results}
        )

        # If no EXA client, return mock data for development
        if not self.exa:
            logger.warning("EXA API key not configured, returning mock data")
            return self._get_mock_insights(query, region)

        try:
            # Construct search query
            search_query = query
            if region:
                search_query += f" {region}"

            # Use the official Exa client for search
            search_results = self.exa.search_and_contents(
                search_query,
                num_results=max_results,
                use_autoprompt=True,  # Let Exa optimize the query
                category="research",  # Focus on research content
                text={"max_characters": 500}  # Limit snippet length
            )

            # Process results
            results = []
            for item in search_results.results:
                results.append({
                    "title": item.title,
                    "url": item.url,
                    "snippet": item.text[:500] if hasattr(item, 'text') else item.highlights[0] if hasattr(item, 'highlights') and item.highlights else "",
                    "score": item.score if hasattr(item, 'score') else 0.9,
                    "published_date": item.published_date if hasattr(item, 'published_date') else None,
                })

            provenance = Provenance(
                source=f"EXA: {query[:50]}",
                retrieved_at=datetime.now(),
                method="EXA",
                url="https://exa.ai",
            )

            result = {
                "query": query,
                "region": region,
                "results": results,
                "provenance": provenance.model_dump(),
            }

            log_tool_result(context, True, result=result)
            return ToolResponse(success=True, data=result, provenance=provenance)

        except Exception as e:
            error_msg = f"Failed to search with EXA: {str(e)}"
            logger.error(error_msg, exc_info=True)
            log_tool_result(context, False, error=error_msg)
            return ToolResponse(success=False, error=error_msg)

    def _get_mock_insights(self, query: str, region: Optional[str] = None) -> ToolResponse:
        """
        Return mock market insights for development/testing.

        Args:
            query: Search query
            region: Optional region filter

        Returns:
            ToolResponse with mock data
        """
        mock_results = []

        if "economic" in query.lower():
            mock_results.append({
                "title": "Global Economic Outlook 2024",
                "url": "https://example.com/economic-outlook",
                "snippet": "The global economy shows signs of resilience despite ongoing challenges. Growth projections for major economies remain cautiously optimistic...",
                "score": 0.95,
                "published_date": "2024-01-15",
            })

        if "inflation" in query.lower():
            mock_results.append({
                "title": "Central Bank Policy Responses to Inflation",
                "url": "https://example.com/inflation-policy",
                "snippet": "Central banks globally are navigating the delicate balance between controlling inflation and supporting economic growth...",
                "score": 0.92,
                "published_date": "2024-01-10",
            })

        if "market" in query.lower() or "equity" in query.lower():
            mock_results.append({
                "title": "Equity Market Valuations and Forward Returns",
                "url": "https://example.com/equity-valuations",
                "snippet": "Current equity valuations suggest mixed prospects across regions. US markets trade at premium multiples while emerging markets offer value...",
                "score": 0.88,
                "published_date": "2024-01-08",
            })

        if "flow" in query.lower() or "fund" in query.lower():
            mock_results.append({
                "title": "Fund Flow Trends: Rotation into Fixed Income",
                "url": "https://example.com/fund-flows",
                "snippet": "Recent fund flow data shows significant rotation from growth equities into fixed income as investors seek yield in a higher rate environment...",
                "score": 0.90,
                "published_date": "2024-01-12",
            })

        if region:
            mock_results.append({
                "title": f"{region} Market Analysis and Opportunities",
                "url": f"https://example.com/{region.lower()}-analysis",
                "snippet": f"In-depth analysis of {region} markets reveals sector-specific opportunities. Technology and healthcare sectors show particular promise...",
                "score": 0.85,
                "published_date": "2024-01-05",
            })

        # Add general market insight if no specific results
        if not mock_results:
            mock_results.append({
                "title": "Market Strategy Update",
                "url": "https://example.com/strategy-update",
                "snippet": "Diversification remains key in current market environment. Balance between growth and value, with geographic diversification...",
                "score": 0.80,
                "published_date": "2024-01-01",
            })

        provenance = Provenance(
            source=f"EXA_MOCK: {query[:50]}",
            retrieved_at=datetime.now(),
            method="EXA",
            url="mock://exa",
        )

        result = {
            "query": query,
            "region": region,
            "results": mock_results,
            "provenance": provenance.model_dump(),
        }

        return ToolResponse(success=True, data=result, provenance=provenance)

    def extract_key_insights(self, search_results: List[Dict]) -> List[str]:
        """
        Extract key insights from search results.

        Args:
            search_results: List of search result items

        Returns:
            List of key insight strings
        """
        insights = []
        for result in search_results[:5]:  # Top 5 results
            if result.get("snippet"):
                # Extract first sentence or key phrase
                snippet = result["snippet"]
                if "." in snippet:
                    insight = snippet.split(".")[0] + "."
                else:
                    insight = snippet[:100] + "..."
                insights.append(insight)

        return insights