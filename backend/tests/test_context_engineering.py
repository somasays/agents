"""Integration tests for context engineering with LanceDB and RAG."""

import asyncio
import pytest
from datetime import datetime
from typing import Dict, Any
import os

from src.utils.knowledge_manager import KnowledgeManager
from src.utils.tool_interceptor import ToolInterceptor
from src.agents.econ_agent import create_econ_agent
from src.agents.flows_agent import create_flows_agent
from src.agents.synthesis_agent import create_synthesis_agent


class TestKnowledgeManager:
    """Test knowledge manager functionality."""

    def setup_method(self):
        """Set up test knowledge manager with test database."""
        self.knowledge_manager = KnowledgeManager(
            table_name="test_investment_context",
            uri="data/test_lancedb",
            max_results=5,
        )

    def teardown_method(self):
        """Clean up test database."""
        self.knowledge_manager.clear()

    def test_add_fred_response(self):
        """Test adding FRED tool response to knowledge base."""
        fred_response = {
            "region": "US",
            "indicators": {
                "gdp": {"value": 2.5, "date": "2024-01-01"},
                "inflation": {"value": 3.2, "date": "2024-01-01"},
                "interest_rate": {"value": 5.25, "date": "2024-01-01"},
            },
        }

        self.knowledge_manager.add_tool_response(
            tool_name="FRED",
            query="US economic indicators",
            response=fred_response,
            metadata={"region": "US", "asset_type": "Equity"},
        )

        # Test search
        results = self.knowledge_manager.search("US GDP inflation")
        assert len(results) > 0

    def test_add_tavily_response(self):
        """Test adding Tavily search response to knowledge base."""
        tavily_response = {
            "results": [
                {
                    "title": "Fed Signals Rate Cuts",
                    "snippet": "Federal Reserve officials signal potential rate cuts in 2024...",
                    "url": "https://example.com/fed-news",
                },
                {
                    "title": "Economic Growth Slows",
                    "snippet": "US economic growth shows signs of slowing in Q4...",
                    "url": "https://example.com/growth-news",
                },
            ],
            "answer": "Fed considering rate cuts amid slowing growth",
        }

        self.knowledge_manager.add_tool_response(
            tool_name="Tavily",
            query="Federal Reserve policy outlook",
            response=tavily_response,
            metadata={"region": "US", "topic": "monetary_policy"},
        )

        # Test search
        results = self.knowledge_manager.search("Federal Reserve rate cuts")
        assert len(results) > 0

    def test_add_yfinance_response(self):
        """Test adding YFinance market data to knowledge base."""
        yfinance_response = {
            "symbol": "SPY",
            "price": 450.25,
            "change_percent": 1.2,
            "volume": 75000000,
            "market_cap": 400000000000,
            "pe_ratio": 22.5,
        }

        self.knowledge_manager.add_tool_response(
            tool_name="YFinance",
            query="SPY",
            response=yfinance_response,
            metadata={"asset_type": "Equity", "region": "US"},
        )

        # Test search
        results = self.knowledge_manager.search("SPY market cap PE ratio")
        assert len(results) > 0

    def test_hybrid_search(self):
        """Test hybrid search combining vector and keyword search."""
        # Add multiple documents
        self.knowledge_manager.add_tool_response(
            tool_name="FRED",
            query="Europe indicators",
            response={
                "region": "Europe",
                "indicators": {"gdp": {"value": 1.5}, "inflation": {"value": 2.8}},
            },
        )

        self.knowledge_manager.add_tool_response(
            tool_name="FRED",
            query="Asia indicators",
            response={
                "region": "Asia",
                "indicators": {"gdp": {"value": 4.2}, "inflation": {"value": 2.1}},
            },
        )

        # Search for Europe-specific content
        results = self.knowledge_manager.search("Europe GDP growth")
        assert len(results) > 0

    def test_knowledge_stats(self):
        """Test getting knowledge base statistics."""
        # Add some data
        for i in range(3):
            self.knowledge_manager.add_tool_response(
                tool_name="Test",
                query=f"Query {i}",
                response={"data": f"Response {i}"},
            )

        stats = self.knowledge_manager.get_stats()
        assert "table_name" in stats
        assert stats["table_name"] == "test_investment_context"
        assert "search_type" in stats
        assert stats["search_type"] == "hybrid"


class TestToolInterceptor:
    """Test tool response interception."""

    def setup_method(self):
        """Set up test interceptor and knowledge manager."""
        self.knowledge_manager = KnowledgeManager(
            table_name="test_interceptor",
            uri="data/test_interceptor_db",
        )
        self.interceptor = ToolInterceptor(self.knowledge_manager)

    def teardown_method(self):
        """Clean up test database."""
        self.knowledge_manager.clear()

    def test_capture_response(self):
        """Test capturing tool response."""
        self.interceptor.capture_response(
            tool_name="TestTool",
            query="test query",
            response={"result": "test data"},
            metadata={"test": "metadata"},
        )

        # Verify data was captured
        results = self.knowledge_manager.search("test query")
        assert len(results) > 0

    def test_intercept_decorator(self):
        """Test interceptor decorator on tool functions."""

        @self.interceptor.intercept_tool("TestTool")
        def test_tool(query: str) -> Dict:
            return {"query": query, "result": "processed"}

        # Call the intercepted function
        result = test_tool("find economic data")

        # Verify result is unchanged
        assert result["query"] == "find economic data"
        assert result["result"] == "processed"

        # Verify response was captured
        results = self.knowledge_manager.search("find economic data")
        assert len(results) > 0

    @pytest.mark.asyncio
    async def test_async_intercept_decorator(self):
        """Test interceptor decorator on async tool functions."""

        @self.interceptor.intercept_tool("AsyncTestTool")
        async def async_test_tool(query: str) -> Dict:
            await asyncio.sleep(0.1)  # Simulate async work
            return {"query": query, "result": "async processed"}

        # Call the intercepted async function
        result = await async_test_tool("async economic query")

        # Verify result is unchanged
        assert result["query"] == "async economic query"
        assert result["result"] == "async processed"

        # Verify response was captured
        results = self.knowledge_manager.search("async economic query")
        assert len(results) > 0


class TestAgentWithKnowledge:
    """Test agents with knowledge base integration."""

    def setup_method(self):
        """Set up test knowledge base and agents."""
        self.knowledge_manager = KnowledgeManager(
            table_name="test_agent_knowledge",
            uri="data/test_agent_db",
        )
        self.knowledge = self.knowledge_manager.knowledge

        # Pre-populate knowledge base with test data
        self._populate_test_knowledge()

    def teardown_method(self):
        """Clean up test database."""
        self.knowledge_manager.clear()

    def _populate_test_knowledge(self):
        """Add test data to knowledge base."""
        # Add economic data
        self.knowledge_manager.add_tool_response(
            tool_name="FRED",
            query="US economic indicators",
            response={
                "region": "US",
                "indicators": {
                    "gdp": {"value": 2.8, "date": "2024-01-01"},
                    "inflation": {"value": 3.5, "date": "2024-01-01"},
                },
            },
            metadata={"region": "US", "asset_type": "Equity"},
        )

        # Add flow data
        self.knowledge_manager.add_tool_response(
            tool_name="YFinance",
            query="SPY ETF flows",
            response={
                "symbol": "SPY",
                "net_flows": 15000000000,
                "momentum": "positive",
            },
            metadata={"region": "US", "product_type": "Equities"},
        )

    def test_econ_agent_with_knowledge(self):
        """Test economic agent with knowledge base."""
        # Create agent with knowledge
        agent = create_econ_agent(self.knowledge)

        # Verify agent has knowledge configured
        assert agent.knowledge is not None
        assert agent.search_knowledge == True

    def test_flows_agent_with_knowledge(self):
        """Test flows agent with knowledge base."""
        # Create agent with knowledge
        agent = create_flows_agent(self.knowledge)

        # Verify agent has knowledge configured
        assert agent.knowledge is not None
        assert agent.search_knowledge == True

    def test_synthesis_agent_with_knowledge(self):
        """Test synthesis agent with knowledge base."""
        # Create agent with knowledge
        agent = create_synthesis_agent(self.knowledge)

        # Verify agent has knowledge configured
        assert agent.knowledge is not None
        assert agent.search_knowledge == True


class TestTokenUsageReduction:
    """Test token usage reduction with contextual retrieval."""

    def setup_method(self):
        """Set up for token usage tests."""
        self.knowledge_manager = KnowledgeManager(
            table_name="test_token_usage",
            uri="data/test_token_db",
        )

    def teardown_method(self):
        """Clean up."""
        self.knowledge_manager.clear()

    def test_large_dataset_handling(self):
        """Test handling of large datasets with selective retrieval."""
        # Add large amount of data
        for i in range(100):
            self.knowledge_manager.add_tool_response(
                tool_name="FRED",
                query=f"Series {i}",
                response={
                    "series_data": [
                        {"date": f"2024-01-{j:02d}", "value": j * 1.5}
                        for j in range(1, 31)
                    ]
                },
            )

        # Search should return limited results
        results = self.knowledge_manager.search(
            "Series 50", num_results=5  # Only get top 5 results
        )

        # Verify we get limited results despite large dataset
        assert len(results) <= 5

    def test_context_relevance(self):
        """Test that retrieved context is relevant to query."""
        # Add diverse data
        self.knowledge_manager.add_tool_response(
            tool_name="FRED",
            query="US GDP",
            response={"indicator": "GDP", "value": 2.5, "region": "US"},
        )

        self.knowledge_manager.add_tool_response(
            tool_name="FRED",
            query="Europe inflation",
            response={"indicator": "inflation", "value": 3.0, "region": "Europe"},
        )

        self.knowledge_manager.add_tool_response(
            tool_name="YFinance",
            query="AAPL stock",
            response={"symbol": "AAPL", "price": 180.50},
        )

        # Search for US-specific content
        us_results = self.knowledge_manager.search("US economic GDP")

        # Search for Europe-specific content
        europe_results = self.knowledge_manager.search("Europe inflation rates")

        # Results should be different and relevant
        assert us_results != europe_results


def test_end_to_end_workflow():
    """Test complete workflow with context engineering."""
    # This is a simplified end-to-end test
    knowledge_manager = KnowledgeManager(
        table_name="test_e2e",
        uri="data/test_e2e_db",
    )

    try:
        # 1. Add tool responses
        knowledge_manager.add_tool_response(
            tool_name="FRED",
            query="US indicators",
            response={"gdp": 2.5, "inflation": 3.2},
        )

        # 2. Create agents with knowledge
        knowledge = knowledge_manager.knowledge
        econ_agent = create_econ_agent(knowledge)
        flows_agent = create_flows_agent(knowledge)
        synthesis_agent = create_synthesis_agent(knowledge)

        # 3. Verify agents can search knowledge
        assert econ_agent.search_knowledge == True
        assert flows_agent.search_knowledge == True
        assert synthesis_agent.search_knowledge == True

        # 4. Test knowledge retrieval
        results = knowledge_manager.search("US GDP inflation")
        assert len(results) > 0

        print("✅ End-to-end context engineering test passed")

    finally:
        knowledge_manager.clear()


if __name__ == "__main__":
    # Run basic tests
    print("Running context engineering tests...")

    # Test knowledge manager
    km_test = TestKnowledgeManager()
    km_test.setup_method()
    km_test.test_add_fred_response()
    km_test.test_add_tavily_response()
    km_test.test_add_yfinance_response()
    km_test.test_hybrid_search()
    km_test.teardown_method()
    print("✅ Knowledge Manager tests passed")

    # Test tool interceptor
    ti_test = TestToolInterceptor()
    ti_test.setup_method()
    ti_test.test_capture_response()
    ti_test.test_intercept_decorator()
    asyncio.run(ti_test.test_async_intercept_decorator())
    ti_test.teardown_method()
    print("✅ Tool Interceptor tests passed")

    # Test agents with knowledge
    ak_test = TestAgentWithKnowledge()
    ak_test.setup_method()
    ak_test.test_econ_agent_with_knowledge()
    ak_test.test_flows_agent_with_knowledge()
    ak_test.test_synthesis_agent_with_knowledge()
    ak_test.teardown_method()
    print("✅ Agent with Knowledge tests passed")

    # Test token usage reduction
    tu_test = TestTokenUsageReduction()
    tu_test.setup_method()
    tu_test.test_large_dataset_handling()
    tu_test.test_context_relevance()
    tu_test.teardown_method()
    print("✅ Token Usage Reduction tests passed")

    # Run end-to-end test
    test_end_to_end_workflow()

    print("\n🎉 All context engineering tests passed!")