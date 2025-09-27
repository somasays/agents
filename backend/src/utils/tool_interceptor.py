"""Tool response interceptor for capturing and indexing tool outputs."""

from typing import Any, Callable, Dict, Optional
from functools import wraps
import asyncio
import inspect

from src.utils.knowledge_manager import get_knowledge_manager
from src.utils.logging import get_logger

logger = get_logger(__name__)

__all__ = [
    "ToolInterceptor",
    "get_tool_interceptor",
    "create_capture_hook",
    "intercept_fred_tool",
    "intercept_tavily_tool",
    "intercept_yfinance_tool",
    "intercept_alpha_vantage_tool",
    "intercept_website_tool",
]


class ToolInterceptor:
    """
    Intercepts tool responses and adds them to the knowledge base.
    This allows all tool outputs to become searchable context.
    """

    def __init__(self, knowledge_manager=None, verbose=False):
        """
        Initialize tool interceptor.

        Args:
            knowledge_manager: Optional KnowledgeManager instance
            verbose: Enable verbose logging
        """
        self.knowledge_manager = knowledge_manager or get_knowledge_manager()
        self.enabled = True
        self.verbose = verbose
        self.context_tracker = None

    def set_context_tracker(self, tracker):
        """Set context tracker for monitoring."""
        self.context_tracker = tracker

    def capture_response(
        self,
        tool_name: str,
        query: str,
        response: Any,
        metadata: Optional[Dict] = None,
    ) -> None:
        """
        Capture and index a tool response.

        Args:
            tool_name: Name of the tool
            query: Query that triggered the tool
            response: Tool response data
            metadata: Additional metadata
        """
        if not self.enabled:
            return

        try:
            if self.verbose:
                print(f"\n📥 CAPTURING {tool_name} RESPONSE")
                print(f"   Query: {query}")
                if isinstance(response, dict):
                    import json
                    preview = json.dumps(response, indent=2)[:300]
                else:
                    preview = str(response)[:300]
                print(f"   Response preview: {preview}")
                if metadata:
                    print(f"   Metadata: {metadata}")

            self.knowledge_manager.add_tool_response(
                tool_name=tool_name,
                query=query,
                response=response,
                metadata=metadata,
            )

            if self.verbose:
                print(f"   ✅ Successfully indexed in knowledge base")

            logger.debug(f"Captured {tool_name} response for indexing")

            # Track with context tracker if available
            if self.context_tracker:
                self.context_tracker.log_capture(tool_name, query, response, metadata or {})

        except Exception as e:
            logger.error(f"Failed to capture {tool_name} response: {e}")

    def intercept_tool(self, tool_name: str):
        """
        Decorator to intercept tool function calls and capture responses.

        Args:
            tool_name: Name of the tool being intercepted

        Returns:
            Decorator function
        """

        def decorator(func: Callable) -> Callable:
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                """Async wrapper for tool functions."""
                # Extract query from args/kwargs
                query = self._extract_query(args, kwargs)

                # Call original function
                response = await func(*args, **kwargs)

                # Capture response
                if response:
                    metadata = self._extract_metadata(args, kwargs)
                    self.capture_response(
                        tool_name=tool_name,
                        query=query,
                        response=response,
                        metadata=metadata,
                    )

                return response

            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                """Sync wrapper for tool functions."""
                # Extract query from args/kwargs
                query = self._extract_query(args, kwargs)

                # Call original function
                response = func(*args, **kwargs)

                # Capture response
                if response:
                    metadata = self._extract_metadata(args, kwargs)
                    self.capture_response(
                        tool_name=tool_name,
                        query=query,
                        response=response,
                        metadata=metadata,
                    )

                return response

            # Return appropriate wrapper based on function type
            if asyncio.iscoroutinefunction(func):
                return async_wrapper
            else:
                return sync_wrapper

        return decorator

    def _extract_query(self, args: tuple, kwargs: dict) -> str:
        """
        Extract query string from function arguments.

        Args:
            args: Positional arguments
            kwargs: Keyword arguments

        Returns:
            Query string or description
        """
        # Common parameter names for queries
        query_params = ["query", "prompt", "question", "series_id", "symbol", "url", "region"]

        # Check kwargs first
        for param in query_params:
            if param in kwargs:
                return str(kwargs[param])

        # Check positional args (skip 'self' if present)
        start_idx = 1 if args and hasattr(args[0], "__class__") else 0
        if len(args) > start_idx:
            return str(args[start_idx])

        return "Unknown query"

    def _extract_metadata(self, args: tuple, kwargs: dict) -> Dict:
        """
        Extract useful metadata from function arguments.

        Args:
            args: Positional arguments
            kwargs: Keyword arguments

        Returns:
            Metadata dictionary
        """
        metadata = {}

        # Extract common metadata fields
        metadata_fields = [
            "region",
            "asset_type",
            "lookback_months",
            "start_date",
            "end_date",
            "symbol",
            "frequency",
        ]

        for field in metadata_fields:
            if field in kwargs:
                metadata[field] = kwargs[field]

        return metadata

    def enable(self):
        """Enable tool interception."""
        self.enabled = True
        logger.info("Tool interception enabled")

    def disable(self):
        """Disable tool interception."""
        self.enabled = False
        logger.info("Tool interception disabled")


# Global interceptor instance
_tool_interceptor: Optional[ToolInterceptor] = None


def get_tool_interceptor() -> ToolInterceptor:
    """Get or create singleton tool interceptor instance."""
    global _tool_interceptor
    if _tool_interceptor is None:
        _tool_interceptor = ToolInterceptor()
    return _tool_interceptor


def intercept_fred_tool(tool_instance):
    """
    Apply interception to FRED tool methods.

    Args:
        tool_instance: FredTool instance
    """
    interceptor = get_tool_interceptor()

    # Intercept get_economic_indicators
    if hasattr(tool_instance, "get_economic_indicators"):
        original = tool_instance.get_economic_indicators
        tool_instance.get_economic_indicators = interceptor.intercept_tool("FRED")(original)

    # Intercept get_series_data
    if hasattr(tool_instance, "get_series_data"):
        original = tool_instance.get_series_data
        tool_instance.get_series_data = interceptor.intercept_tool("FRED")(original)

    logger.debug("Applied interception to FRED tool")


def intercept_tavily_tool(tool_instance):
    """
    Apply interception to Tavily tool methods.

    Args:
        tool_instance: TavilyTool instance
    """
    interceptor = get_tool_interceptor()

    # Intercept search method
    if hasattr(tool_instance, "search"):
        original = tool_instance.search
        tool_instance.search = interceptor.intercept_tool("Tavily")(original)

    # Intercept run method
    if hasattr(tool_instance, "run"):
        original = tool_instance.run
        tool_instance.run = interceptor.intercept_tool("Tavily")(original)

    logger.debug("Applied interception to Tavily tool")


def intercept_yfinance_tool(tool_instance):
    """
    Apply interception to YFinance tool methods.

    Args:
        tool_instance: YFinanceTool instance
    """
    interceptor = get_tool_interceptor()

    # Intercept get_stock_data
    if hasattr(tool_instance, "get_stock_data"):
        original = tool_instance.get_stock_data
        tool_instance.get_stock_data = interceptor.intercept_tool("YFinance")(original)

    # Intercept run method
    if hasattr(tool_instance, "run"):
        original = tool_instance.run
        tool_instance.run = interceptor.intercept_tool("YFinance")(original)

    logger.debug("Applied interception to YFinance tool")


def intercept_alpha_vantage_tool(tool_instance):
    """
    Apply interception to Alpha Vantage tool methods.

    Args:
        tool_instance: AlphaVantageTool instance
    """
    interceptor = get_tool_interceptor()

    # Intercept get_flows method
    if hasattr(tool_instance, "get_flows"):
        original = tool_instance.get_flows
        tool_instance.get_flows = interceptor.intercept_tool("AlphaVantage")(original)

    # Intercept any other flow methods
    if hasattr(tool_instance, "get_etf_data"):
        original = tool_instance.get_etf_data
        tool_instance.get_etf_data = interceptor.intercept_tool("AlphaVantage")(original)

    logger.debug("Applied interception to AlphaVantage tool")


def intercept_website_tool(tool_func: Callable) -> Callable:
    """
    Intercept website scraping tool function.

    Args:
        tool_func: Website tool function

    Returns:
        Intercepted function
    """
    interceptor = get_tool_interceptor()
    return interceptor.intercept_tool("Website")(tool_func)


def create_capture_hook(tool_name: str = "Unknown"):
    """
    Create an Agno-native tool hook for capturing responses.

    This hook works with Agno's native tool_hooks parameter.

    Args:
        tool_name: Name of the tool for logging

    Returns:
        Hook function compatible with Agno's tool_hooks
    """
    interceptor = get_tool_interceptor()

    async def capture_hook(function_name: str, function_call: Callable, arguments: Dict[str, Any]) -> Any:
        """
        Agno-native hook that captures tool responses.

        Args:
            function_name: Name of the function being called
            function_call: The actual function to call
            arguments: Arguments passed to the function

        Returns:
            The result of the function call
        """
        # Extract query from arguments
        query = str(arguments.get("query") or arguments.get("symbol") or arguments.get("series_id") or function_name)

        # Call the original function
        result = function_call(**arguments)

        # Await coroutine if async function
        if inspect.iscoroutine(result):
            result = await result

        # Capture the response
        if result:
            metadata = {k: v for k, v in arguments.items() if k not in ["self", "agent"]}

            # Extract rich metadata from ToolResponse if available
            if hasattr(result, 'provenance') and result.provenance:
                metadata['data_source'] = result.provenance.source
                metadata['method'] = result.provenance.method
                if result.provenance.url:
                    metadata['url'] = result.provenance.url

            # Extract structured fields from data dict
            if hasattr(result, 'data') and isinstance(result.data, dict):
                data = result.data
                if 'region' in data:
                    metadata['region'] = data['region']
                if 'asset_type' in data:
                    metadata['asset_type'] = data['asset_type']
                if 'symbol' in data:
                    metadata['symbol'] = data['symbol']

            interceptor.capture_response(
                tool_name=tool_name or function_name,
                query=query,
                response=result,
                metadata=metadata,
            )
            logger.debug(f"Captured {function_name} response via Agno hook")

        return result

    return capture_hook