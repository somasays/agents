"""Context tracker for monitoring knowledge operations in the workflow."""

from typing import List, Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass, field
import json

from src.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ContextOperation:
    """Represents a single context operation (search or capture)."""
    timestamp: datetime
    operation: str  # 'search', 'capture', 'retrieve'
    agent: str
    query: Optional[str] = None
    tool: Optional[str] = None
    results_count: int = 0
    content_preview: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ContextTracker:
    """
    Tracks and monitors all context engineering operations.
    Provides visibility into what context is retrieved and stored.
    """

    def __init__(self):
        """Initialize context tracker."""
        self.operations: List[ContextOperation] = []
        self.knowledge_manager = None
        self.verbose = True

    def set_knowledge_manager(self, km):
        """Set reference to knowledge manager for tracking."""
        self.knowledge_manager = km

    def log_search(self, agent: str, query: str, results: List[Any]) -> None:
        """
        Log a knowledge search operation.

        Args:
            agent: Name of agent performing search
            query: Search query
            results: Search results
        """
        # Extract preview from first result
        preview = None
        if results and len(results) > 0:
            first = results[0]
            if isinstance(first, dict):
                preview = first.get('content', str(first))[:200]
            else:
                preview = str(first)[:200]

        op = ContextOperation(
            timestamp=datetime.now(),
            operation='search',
            agent=agent,
            query=query,
            results_count=len(results),
            content_preview=preview
        )
        self.operations.append(op)

        if self.verbose:
            self._print_search(op)

    def log_capture(self, tool: str, query: str, response: Any, metadata: Dict) -> None:
        """
        Log a tool response capture operation.

        Args:
            tool: Tool name
            query: Original query
            response: Tool response
            metadata: Capture metadata
        """
        # Extract preview from response
        preview = None
        if isinstance(response, dict):
            preview = json.dumps(response, indent=2)[:200]
        else:
            preview = str(response)[:200]

        op = ContextOperation(
            timestamp=datetime.now(),
            operation='capture',
            agent='system',
            tool=tool,
            query=query,
            content_preview=preview,
            metadata=metadata
        )
        self.operations.append(op)

        if self.verbose:
            self._print_capture(op)

    def log_retrieve(self, agent: str, context: str) -> None:
        """
        Log when an agent retrieves context.

        Args:
            agent: Agent name
            context: Retrieved context
        """
        op = ContextOperation(
            timestamp=datetime.now(),
            operation='retrieve',
            agent=agent,
            content_preview=context[:200] if context else None
        )
        self.operations.append(op)

        if self.verbose:
            self._print_retrieve(op)

    def _print_search(self, op: ContextOperation) -> None:
        """Pretty print a search operation."""
        print(f"\n🔍 CONTEXT SEARCH by {op.agent}")
        print(f"   Query: {op.query}")
        print(f"   Results: {op.results_count} documents found")
        if op.content_preview:
            print(f"   Preview: {op.content_preview[:100]}...")

    def _print_capture(self, op: ContextOperation) -> None:
        """Pretty print a capture operation."""
        print(f"\n📥 CONTEXT CAPTURE from {op.tool}")
        print(f"   Query: {op.query}")
        if op.content_preview:
            print(f"   Content: {op.content_preview[:100]}...")
        if op.metadata:
            print(f"   Metadata: {op.metadata}")

    def _print_retrieve(self, op: ContextOperation) -> None:
        """Pretty print a retrieve operation."""
        print(f"\n📤 CONTEXT RETRIEVED by {op.agent}")
        if op.content_preview:
            print(f"   Context: {op.content_preview[:100]}...")

    def get_summary(self) -> Dict[str, Any]:
        """Get summary statistics of context operations."""
        searches = [op for op in self.operations if op.operation == 'search']
        captures = [op for op in self.operations if op.operation == 'capture']
        retrieves = [op for op in self.operations if op.operation == 'retrieve']

        # Group by agent
        agent_searches = {}
        for op in searches:
            if op.agent not in agent_searches:
                agent_searches[op.agent] = []
            agent_searches[op.agent].append({
                'query': op.query,
                'results': op.results_count
            })

        # Group captures by tool
        tool_captures = {}
        for op in captures:
            if op.tool not in tool_captures:
                tool_captures[op.tool] = 0
            tool_captures[op.tool] += 1

        return {
            'total_operations': len(self.operations),
            'searches': {
                'count': len(searches),
                'by_agent': agent_searches,
                'total_results': sum(op.results_count for op in searches)
            },
            'captures': {
                'count': len(captures),
                'by_tool': tool_captures
            },
            'retrieves': {
                'count': len(retrieves),
                'agents': list(set(op.agent for op in retrieves))
            }
        }

    def print_summary(self) -> None:
        """Print a formatted summary of context operations."""
        summary = self.get_summary()

        print("\n" + "="*80)
        print("CONTEXT ENGINEERING SUMMARY")
        print("="*80)

        print(f"\n📊 Total Operations: {summary['total_operations']}")

        print(f"\n🔍 Searches: {summary['searches']['count']}")
        for agent, searches in summary['searches']['by_agent'].items():
            print(f"   {agent}:")
            for search in searches:
                print(f"      - Query: '{search['query']}' → {search['results']} results")

        print(f"\n📥 Captures: {summary['captures']['count']}")
        for tool, count in summary['captures']['by_tool'].items():
            print(f"   {tool}: {count} responses captured")

        print(f"\n📤 Retrieves: {summary['retrieves']['count']}")
        if summary['retrieves']['agents']:
            print(f"   Agents: {', '.join(summary['retrieves']['agents'])}")

        print("\n" + "="*80)


# Singleton instance
_context_tracker: Optional[ContextTracker] = None


def get_context_tracker() -> ContextTracker:
    """Get or create singleton context tracker instance."""
    global _context_tracker
    if _context_tracker is None:
        _context_tracker = ContextTracker()
    return _context_tracker