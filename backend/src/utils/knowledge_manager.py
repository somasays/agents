"""Knowledge manager for context engineering using LanceDB and Agno's native RAG."""

import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

from agno.knowledge.embedder.openai import OpenAIEmbedder
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.reranker.cohere import CohereReranker

from src.config.settings import get_settings
from src.utils.logging import get_logger
from src.utils.logged_vectordb import LoggedLanceDb

logger = get_logger(__name__)


class KnowledgeManager:
    """
    Manages knowledge base for contextual retrieval using Agno's native capabilities.
    Uses LanceDB for local vector storage with OpenAI embeddings.
    """

    def __init__(
        self,
        table_name: str = "investment_context",
        uri: str = "tmp/lancedb",
        max_results: int = 10,
    ):
        """
        Initialize knowledge manager with LanceDB.

        Args:
            table_name: Name of the LanceDB table
            uri: Path to LanceDB storage
            max_results: Maximum number of results to retrieve
        """
        self.settings = get_settings()
        self.table_name = table_name
        self.uri = uri
        self.max_results = max_results

        # Validate OpenAI API key
        if not self.settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY not found in settings. Please check your .env file.")

        logger.debug(f"Using OpenAI API key: {self.settings.openai_api_key[:20]}...")

        # Create directory if it doesn't exist
        Path(uri).parent.mkdir(parents=True, exist_ok=True)

        # Initialize embedder with validated API key
        self.embedder = OpenAIEmbedder(
            id="text-embedding-3-small",
            api_key=self.settings.openai_api_key,
        )

        # Initialize vector database with logging
        self.vector_db = LoggedLanceDb(
            table_name=table_name,
            uri=uri,
            embedder=self.embedder,
            verbose=True,
        )

        # Initialize knowledge base
        self.knowledge = Knowledge(
            name="Investment Context Knowledge Base",
            description="Context engineering for investment workflow using Agno RAG",
            vector_db=self.vector_db,
            max_results=max_results,
        )

        logger.info(
            f"Knowledge manager initialized with LanceDB",
            table_name=table_name,
            uri=uri,
        )

    async def add_tool_response_async(
        self,
        tool_name: str,
        query: str,
        response: Any,
        metadata: Optional[Dict] = None,
    ) -> None:
        """
        Add tool response to knowledge base with metadata (async).

        Args:
            tool_name: Name of the tool (FRED, Tavily, YFinance, etc.)
            query: Original query that triggered the tool
            response: Tool response data
            metadata: Additional metadata (region, asset_type, etc.)
        """
        try:
            # Format content based on tool type
            content = self._format_tool_response(tool_name, response)

            # Prepare metadata
            doc_metadata = {
                "tool": self._normalize_tool_name(tool_name),
                "query": query[:100],
                "timestamp": datetime.now().isoformat(),
                **(metadata or {}),
            }

            # Enrich with data category classification
            doc_metadata["data_category"] = self._classify_data_category(tool_name, response)

            # Ensure region and asset_type are extracted if not already present
            if 'region' not in doc_metadata:
                region = self._extract_region(response, content)
                if region:
                    doc_metadata['region'] = region

            if 'asset_type' not in doc_metadata:
                asset_type = self._extract_asset_type(response, content)
                if asset_type:
                    doc_metadata['asset_type'] = asset_type

            # For AgentOutput, extract additional structured metadata
            if tool_name == "AgentOutput" and isinstance(response, dict):
                if 'rows' in response and len(response['rows']) > 0:
                    doc_metadata['row_count'] = len(response['rows'])
                    # Extract unique regions and asset/product types
                    regions = set()
                    types = set()
                    for row in response['rows']:
                        if 'region' in row:
                            regions.add(row['region'])
                        if 'asset_type' in row:
                            types.add(row['asset_type'])
                        if 'product_type' in row:
                            types.add(row['product_type'])
                    if regions and 'region' not in doc_metadata:
                        doc_metadata['regions'] = ','.join(sorted(regions))
                    if types and 'asset_type' not in doc_metadata:
                        doc_metadata['types'] = ','.join(sorted(types))

            # Add to knowledge base
            await self.knowledge.add_content_async(
                text_content=content,
                name=f"{tool_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                metadata=doc_metadata,
            )

            logger.debug(
                f"Added {tool_name} response to knowledge base",
                query=query[:50],
                metadata=doc_metadata,
            )

        except Exception as e:
            logger.error(f"Failed to add tool response to knowledge: {e}")

    def add_tool_response(
        self,
        tool_name: str,
        query: str,
        response: Any,
        metadata: Optional[Dict] = None,
    ) -> None:
        """
        Add tool response to knowledge base with metadata (sync wrapper).
        """
        import asyncio
        import threading

        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            def run_in_thread():
                new_loop = asyncio.new_event_loop()
                asyncio.set_event_loop(new_loop)
                try:
                    new_loop.run_until_complete(
                        self.add_tool_response_async(tool_name, query, response, metadata)
                    )
                finally:
                    new_loop.close()

            thread = threading.Thread(target=run_in_thread, daemon=True)
            thread.start()
        else:
            asyncio.run(
                self.add_tool_response_async(tool_name, query, response, metadata)
            )

    def _format_tool_response(self, tool_name: str, response: Any) -> str:
        """
        Format tool response into searchable text content.

        Args:
            tool_name: Name of the tool
            response: Tool response data

        Returns:
            Formatted text content for embedding (cleaned for encoding)
        """
        if tool_name == "FRED":
            content = self._format_fred_response(response)
        elif tool_name == "Tavily":
            content = self._format_tavily_response(response)
        elif tool_name == "YFinance":
            content = self._format_yfinance_response(response)
        elif tool_name == "Website":
            content = self._format_website_response(response)
        elif tool_name == "AgentOutput":
            content = self._format_agent_output(response)
        else:
            content = f"{tool_name} Response:\n{str(response)}"

        return self._sanitize_unicode(content)

    def _sanitize_unicode(self, text: str) -> str:
        """
        Sanitize Unicode characters that may cause encoding issues.

        Args:
            text: Input text with potential Unicode characters

        Returns:
            Text with problematic Unicode characters replaced with ASCII equivalents
        """
        replacements = {
            '\u2014': '--',
            '\u2013': '-',
            '\u2018': "'",
            '\u2019': "'",
            '\u201c': '"',
            '\u201d': '"',
            '\u2026': '...',
            '\u00a0': ' ',
        }

        for unicode_char, ascii_char in replacements.items():
            text = text.replace(unicode_char, ascii_char)

        return text.encode('ascii', errors='ignore').decode('ascii')

    def _format_fred_response(self, response: Dict) -> str:
        """Format FRED economic data response."""
        content = []

        if "region" in response:
            content.append(f"Economic Indicators for {response['region']}")

        if "indicators" in response:
            content.append("\nKey Indicators:")
            for name, data in response["indicators"].items():
                if isinstance(data, dict):
                    value = data.get("value", "N/A")
                    date = data.get("date", "N/A")
                    content.append(f"- {name}: {value} (as of {date})")
                else:
                    content.append(f"- {name}: {data}")

        if "series_data" in response:
            content.append("\nTime Series Summary:")
            series = response["series_data"]
            if isinstance(series, list) and len(series) > 0:
                recent = series[-10:]  # Last 10 observations
                content.append(f"Recent {len(recent)} observations:")
                for obs in recent:
                    content.append(f"  {obs.get('date', 'N/A')}: {obs.get('value', 'N/A')}")

        return "\n".join(content)

    def _format_tavily_response(self, response: Any) -> str:
        """Format Tavily search response."""
        content = []

        if isinstance(response, dict):
            if "results" in response:
                content.append("Search Results:")
                for i, result in enumerate(response["results"][:5], 1):
                    content.append(f"\n{i}. {result.get('title', 'N/A')}")
                    content.append(f"   {result.get('snippet', 'N/A')}")
                    if "url" in result:
                        content.append(f"   Source: {result['url']}")

            if "answer" in response:
                content.append(f"\nSummary: {response['answer']}")
        else:
            content.append(str(response))

        return "\n".join(content)

    def _format_yfinance_response(self, response: Dict) -> str:
        """Format YFinance market data response."""
        content = []

        if "symbol" in response:
            content.append(f"Market Data for {response['symbol']}")

        if "price" in response:
            content.append(f"\nCurrent Price: {response['price']}")

        if "change_percent" in response:
            content.append(f"Change: {response['change_percent']}%")

        if "volume" in response:
            content.append(f"Volume: {response['volume']}")

        if "market_cap" in response:
            content.append(f"Market Cap: {response['market_cap']}")

        if "pe_ratio" in response:
            content.append(f"P/E Ratio: {response['pe_ratio']}")

        return "\n".join(content) if content else str(response)

    def _format_website_response(self, response: Any) -> str:
        """Format website scraping response."""
        if isinstance(response, dict):
            content = []
            if "title" in response:
                content.append(f"Title: {response['title']}")
            if "content" in response:
                # Truncate if too long
                text = str(response["content"])[:2000]
                content.append(f"\nContent:\n{text}")
            if "url" in response:
                content.append(f"\nSource: {response['url']}")
            return "\n".join(content)
        return str(response)

    def _format_agent_output(self, response: Any) -> str:
        """Format agent structured output (EconRow/FlowRow lists)."""
        import json

        content = []

        if isinstance(response, dict):
            agent_type = response.get("agent_type", "Unknown")
            rows = response.get("rows", [])

            content.append(f"Agent Analysis: {agent_type}")
            content.append(f"Generated {len(rows)} analysis rows\n")

            if agent_type == "EconAgent":
                content.append("Economic Analysis Results:")
                for row in rows:
                    content.append(f"\n- Region: {row.get('region', 'N/A')}, Asset: {row.get('asset_type', 'N/A')}")
                    content.append(f"  Growth Score: {row.get('growth', 0):.1f}")
                    content.append(f"  Policy Score: {row.get('policy', 0):.1f}")
                    content.append(f"  Valuation Score: {row.get('valuation', 0):.1f}")
                    content.append(f"  Overall Score: {row.get('score', 0):.1f}")
                    if 'meta' in row:
                        meta = row['meta']
                        content.append(f"  Source: {meta.get('source', 'N/A')}")

            elif agent_type == "FlowsAgent":
                content.append("Fund Flow Analysis Results:")
                for row in rows:
                    content.append(f"\n- Region: {row.get('region', 'N/A')}, Product: {row.get('product_type', 'N/A')}")
                    content.append(f"  Net Flows (6M): ${row.get('net_flows_6m', 0):.1f}B")
                    content.append(f"  Momentum: {row.get('momentum', 0)}")
                    content.append(f"  Strategy Tags: {', '.join(row.get('strategy_tags', []))}")
                    content.append(f"  Flow Score: {row.get('score', 0):.1f}")
                    if 'meta' in row:
                        meta = row['meta']
                        content.append(f"  Source: {meta.get('source', 'N/A')}")
            else:
                # Generic JSON formatting
                content.append(json.dumps(response, indent=2, default=str))

            return "\n".join(content)

        return str(response)

    def search(
        self,
        query: str,
        num_results: Optional[int] = None,
        filters: Optional[Dict] = None,
    ) -> List[Dict]:
        """
        Search knowledge base for relevant context.

        Args:
            query: Search query
            num_results: Number of results to return
            filters: Optional metadata filters

        Returns:
            List of relevant documents
        """
        try:
            # Use Agno's built-in search
            results = self.knowledge.search(
                query=query,
                max_results=num_results or self.max_results,
            )

            logger.debug(f"Knowledge search returned {len(results)} results for: {query[:50]}")
            return results

        except Exception as e:
            logger.error(f"Knowledge search failed: {e}")
            return []

    def clear(self) -> None:
        """Clear all data from knowledge base."""
        try:
            # Clear by deleting all records
            # LanceDB doesn't have a clear method, so we recreate
            import shutil
            if Path(self.uri).exists():
                shutil.rmtree(self.uri)

            # Reinitialize
            Path(self.uri).parent.mkdir(parents=True, exist_ok=True)
            self.vector_db = LoggedLanceDb(
                table_name=self.table_name,
                uri=self.uri,
                embedder=self.embedder,
                verbose=True,
            )
            self.knowledge = Knowledge(
                name="Investment Context Knowledge Base",
                description="Context engineering for investment workflow using Agno RAG",
                vector_db=self.vector_db,
                max_results=self.max_results,
            )
            logger.info("Knowledge base cleared")
        except Exception as e:
            logger.error(f"Failed to clear knowledge base: {e}")

    def _normalize_tool_name(self, tool_name: str) -> str:
        """Normalize tool names for consistent metadata."""
        name_map = {
            "EconAgent": "economic_agent",
            "FlowsAgent": "flows_agent",
            "FRED": "fred",
            "Tavily": "tavily",
            "YFinance": "yfinance",
            "AlphaVantage": "alpha_vantage",
            "Website": "website",
            "AgentOutput": "agent_output",
        }
        return name_map.get(tool_name, tool_name.lower())

    def _classify_data_category(self, tool_name: str, response: Any) -> str:
        """Classify data category for better organization."""
        if tool_name in ["EconAgent", "FRED"]:
            return "economic_indicator"
        elif tool_name in ["FlowsAgent", "AlphaVantage"]:
            return "fund_flows"
        elif tool_name in ["YFinance"]:
            return "market_data"
        elif tool_name in ["Tavily", "Website"]:
            return "web_search"
        elif tool_name == "AgentOutput":
            return "agent_analysis"
        return "other"

    def _extract_region(self, response: Any, content: str) -> Optional[str]:
        """Extract region from response or content."""
        # Try from ToolResponse data
        if hasattr(response, 'data') and isinstance(response.data, dict):
            if 'region' in response.data:
                return response.data['region']

        # Try from content string matching
        regions = ["US", "Europe", "Asia", "Global"]
        for region in regions:
            if region in content[:200]:
                return region

        return None

    def _extract_asset_type(self, response: Any, content: str) -> Optional[str]:
        """Extract asset type from response or content."""
        # Try from ToolResponse data
        if hasattr(response, 'data') and isinstance(response.data, dict):
            if 'asset_type' in response.data:
                return response.data['asset_type']

        # Try from content string matching
        asset_types = ["Equity", "Equities", "Bonds", "Property", "Real Estate", "Alternatives"]
        for asset_type in asset_types:
            if asset_type in content[:200]:
                # Normalize
                if asset_type in ["Equity", "Equities"]:
                    return "Equity"
                elif asset_type in ["Property", "Real Estate"]:
                    return "Property"
                return asset_type

        return None

    def create_indexes(self) -> None:
        """
        Create scalar indexes on metadata columns for optimal filtering.

        Creates:
        - BITMAP indexes on categorical columns (tool, region, asset_type, data_category, data_source)
        - BTREE index on timestamp for range queries
        """
        try:
            import lancedb

            # Access underlying LanceDB table
            lance_table = self.vector_db.get_table()

            # BITMAP indexes for low-cardinality categorical fields
            categorical_fields = ["tool", "region", "asset_type", "data_category", "data_source"]

            for field in categorical_fields:
                try:
                    logger.info(f"Creating BITMAP index on {field}")
                    lance_table.create_index(field, index_type="BITMAP")
                except Exception as e:
                    logger.warning(f"Failed to create BITMAP index on {field}: {e}")

            # BTREE index for timestamp range queries
            try:
                logger.info("Creating BTREE index on timestamp")
                lance_table.create_index("timestamp", index_type="BTREE")
            except Exception as e:
                logger.warning(f"Failed to create BTREE index on timestamp: {e}")

            logger.info("Scalar indexes created successfully")

        except Exception as e:
            logger.error(f"Failed to create indexes: {e}")

    def get_stats(self) -> Dict:
        """Get statistics about the knowledge base."""
        try:
            # Do a broad search to estimate document count
            sample_results = self.search("*", num_results=1000)

            stats = {
                "table_name": self.table_name,
                "uri": self.uri,
                "estimated_documents": len(sample_results),
                "embedder": "text-embedding-3-small",
            }

            return stats

        except Exception as e:
            logger.error(f"Failed to get knowledge stats: {e}")
            return {
                "error": str(e),
                "table_name": self.table_name,
                "uri": self.uri,
            }


# Singleton instance
_knowledge_manager: Optional[KnowledgeManager] = None


def get_knowledge_manager() -> KnowledgeManager:
    """Get or create singleton knowledge manager instance."""
    global _knowledge_manager
    if _knowledge_manager is None:
        _knowledge_manager = KnowledgeManager()
    return _knowledge_manager