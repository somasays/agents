"""EXA search tool wrapper for market insights and research."""

import re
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

        # Initialize Exa client - always attempt to use real API
        if self.api_key and self.api_key != "your_exa_api_key_here":
            self.exa = Exa(api_key=self.api_key)
        else:
            self.exa = None
            logger.error("EXA API key not configured - cannot proceed without real data")

        # Define tools list for Toolkit
        tools = [
            self.search_market_insights,
        ]

        super().__init__(
            name="ExaTool",
            tools=tools,
            instructions="Tool for searching market insights and research documents using EXA API",
        )

    def clean_text(self, text: str) -> str:
        """
        Clean text by removing HTML artifacts and navigation elements.

        Args:
            text: Raw text to clean

        Returns:
            Cleaned text
        """
        if not text:
            return ""

        # Remove [Skip to...] navigation elements
        text = re.sub(r'\[Skip to.*?\]', '', text)
        # Remove \n and \t
        text = text.replace('\n', ' ').replace('\t', ' ')
        # Remove excessive whitespace
        text = ' '.join(text.split())
        # Remove common navigation patterns
        text = re.sub(r'^(Home|Search|Menu|Navigation)\s*', '', text, flags=re.IGNORECASE)

        return text.strip()

    async def search_market_insights(
        self, query: str, region: Optional[str] = None, max_results: int = 5
    ) -> ToolResponse:
        """
        Search for market insights and research.

        Args:
            query: Search query
            region: Optional region filter
            max_results: Maximum number of results (default 5 for quality over quantity)

        Returns:
            ToolResponse with search results
        """
        context = log_tool_call(
            "exa_search",
            {"query": query, "region": region, "max_results": max_results}
        )

        # If no EXA client, return error - we need real data
        if not self.exa:
            error_msg = "EXA API key not configured - cannot fetch real market insights"
            logger.error(error_msg)
            log_tool_result(context, False, error=error_msg)
            return ToolResponse(
                success=False,
                error=error_msg,
                data={"query": query, "region": region, "results": []}
            )

        try:
            # Construct search query
            search_query = query
            if region:
                search_query += f" {region}"

            # Use the official Exa client for search with FULL content
            search_results = self.exa.search_and_contents(
                search_query,
                num_results=max_results,
                use_autoprompt=True,  # Let Exa optimize the query
                category="research",  # Focus on research content
                text={
                    "max_characters": 5000,  # Get substantial content (about 1 page)
                    "include_html_tags": False  # Get clean text only
                },
                highlights={
                    "highlights_per_url": 3,  # Get key excerpts
                    "num_sentences": 3
                }
            )

            # Process results with better content extraction
            results = []
            for item in search_results.results:
                # Extract and clean the content
                content = ""
                if hasattr(item, 'text') and item.text:
                    content = self.clean_text(item.text)
                elif hasattr(item, 'highlights') and item.highlights:
                    # Join highlights if text is not available
                    content = " ".join([self.clean_text(h) for h in item.highlights])
                elif hasattr(item, 'excerpt') and item.excerpt:
                    content = self.clean_text(item.excerpt)

                # Skip results with no meaningful content
                if not content or len(content) < 50:
                    logger.warning(f"Skipping result with insufficient content: {item.url}")
                    continue

                results.append({
                    "title": item.title,
                    "url": item.url,
                    "content": content[:5000],  # Full content up to 5000 chars
                    "score": item.score if hasattr(item, 'score') else 0.9,
                    "published_date": item.published_date if hasattr(item, 'published_date') else None,
                    "highlights": item.highlights if hasattr(item, 'highlights') and item.highlights else None,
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

    # Remove mock data method entirely - we only use real data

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
            content = result.get("content") or result.get("snippet", "")
            if content:
                # Extract first 2-3 sentences as key insight
                sentences = content.split(". ")
                if len(sentences) >= 2:
                    insight = ". ".join(sentences[:2]) + "."
                elif sentences:
                    insight = sentences[0] + "."
                else:
                    insight = content[:200] + "..."
                insights.append(insight.strip())

        return insights