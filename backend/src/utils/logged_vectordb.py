"""Logged vector database wrapper for visibility into retrieval operations."""

from typing import List, Optional
from agno.vectordb.lancedb import LanceDb
from agno.knowledge.document import Document

from src.utils.logging import get_logger

logger = get_logger(__name__)


class LoggedLanceDb(LanceDb):
    """
    LanceDb wrapper that logs all search operations.

    Provides visibility into what documents are being retrieved
    during agent knowledge searches.
    """

    def __init__(self, *args, verbose: bool = True, **kwargs):
        """
        Initialize logged vector database.

        Args:
            verbose: Enable verbose console output for retrievals
            *args, **kwargs: Pass through to LanceDb
        """
        super().__init__(*args, **kwargs)
        self.verbose = verbose
        self.retrieval_count = 0

    def search(self, query: str, limit: int = 5, filters: Optional[dict] = None) -> List[Document]:
        """
        Search vector database with logging.

        Args:
            query: Search query
            limit: Maximum number of results
            filters: Optional metadata filters

        Returns:
            List of retrieved documents
        """
        self.retrieval_count += 1

        if self.verbose:
            print(f"\n🔍 KNOWLEDGE SEARCH #{self.retrieval_count}")
            print(f"   Query: {query[:100]}...")
            print(f"   Limit: {limit}")
            if filters:
                print(f"   Filters: {filters}")

        logger.info(
            "Knowledge search initiated",
            retrieval_id=self.retrieval_count,
            query=query[:200],
            limit=limit,
            filters=filters or {}
        )

        # Call parent search
        results = super().search(query=query, limit=limit, filters=filters)

        if self.verbose:
            print(f"   📚 Retrieved {len(results)} documents:")
            for i, doc in enumerate(results, 1):
                metadata = doc.meta_data or {}
                tool = metadata.get("tool", "Unknown")
                doc_query = metadata.get("query", "N/A")
                print(f"      {i}. [{tool}] {doc_query[:60]}...")
                if "agent" in metadata:
                    print(f"         Agent: {metadata['agent']}")
                if "region" in metadata:
                    print(f"         Region: {metadata['region']}")

        logger.info(
            "Knowledge search completed",
            retrieval_id=self.retrieval_count,
            results_count=len(results),
            document_tools=[doc.meta_data.get("tool", "Unknown") for doc in results if doc.meta_data]
        )

        return results

    def get_retrieval_stats(self) -> dict:
        """Get statistics about retrievals performed."""
        return {
            "total_retrievals": self.retrieval_count,
            "table_name": self.table_name,
            "uri": self.uri
        }