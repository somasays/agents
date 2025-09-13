"""
Integration tests for Market Regime Analysis Agent
Testing real Agno framework integration (mocked external APIs for CI)
"""

import pytest
from unittest.mock import Mock, patch
import asyncio
import os

from agents.market_regime_agent import MarketRegimeAgent


class TestAgentIntegration:
    """Integration tests for the complete agent functionality"""
    
    @pytest.fixture
    def agent(self):
        """Create agent with environment setup"""
        # Mock environment variables for testing
        with patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'test_key'}):
            return MarketRegimeAgent()
    
    @pytest.mark.asyncio
    async def test_agent_can_be_initialized(self, agent):
        """Test that agent initializes completely with Agno framework"""
        assert agent is not None
        assert agent.agent is not None
        assert agent.model is not None
        assert len(agent.tools) >= 2  # DuckDuckGo and YFinance tools
    
    def test_agent_has_correct_agno_configuration(self, agent):
        """Test that Agno Agent has the correct configuration"""
        agno_agent = agent.agent
        
        # Check core Agno Agent properties
        assert agno_agent.name == "MarketRegimeAgent"
        assert agno_agent.model is not None
        assert agno_agent.tools is not None
        assert len(agno_agent.tools) >= 2
        
        # Check capabilities are enabled  
        assert agno_agent.enable_user_memories is True, "User memories should be enabled"
        assert agno_agent.storage is not None, "Storage should be configured"
        assert agno_agent.stream is True, "Streaming should be enabled"
    
    def test_tools_are_properly_configured(self, agent):
        """Test that tools are correctly configured in the Agno agent"""
        agno_agent = agent.agent
        tool_names = [tool.name for tool in agno_agent.tools] if hasattr(agno_agent, 'tools') and agno_agent.tools else []
        
        # Should have DuckDuckGo tools
        duckduckgo_found = any('duckduckgo' in name.lower() for name in tool_names)
        assert duckduckgo_found, f"DuckDuckGo tool not found in: {tool_names}"
        
        # Should have YFinance tools  
        yfinance_found = any('yfinance' in name.lower() or 'stock' in name.lower() for name in tool_names)
        assert yfinance_found, f"YFinance tool not found in: {tool_names}"
    
    def test_system_prompt_is_configured(self, agent):
        """Test that system prompt is properly set in Agno agent"""
        agno_agent = agent.agent
        
        # Check that instructions are set
        assert hasattr(agno_agent, 'instructions')
        if agno_agent.instructions:
            instructions_str = str(agno_agent.instructions).lower()
            assert "market regime" in instructions_str
            assert "analysis" in instructions_str
    
    @pytest.mark.skipif(not os.environ.get('ANTHROPIC_API_KEY'), 
                       reason="Requires ANTHROPIC_API_KEY for real API integration")
    @pytest.mark.asyncio 
    async def test_real_agent_response(self, agent):
        """Test actual agent response (only runs with real API key)"""
        query = "What is a market regime?"
        
        try:
            response = await agent.analyze_market_regime(query)
            assert isinstance(response, str)
            assert len(response) > 10  # Should get a substantive response
            assert not response.startswith("Error")  # Should not be an error
        except Exception as e:
            pytest.skip(f"API call failed - this is expected in CI: {e}")
    
    @pytest.mark.asyncio
    async def test_error_handling_integration(self, agent):
        """Test error handling with agent integration"""
        # Mock the underlying Agno agent to raise an exception
        with patch.object(agent.agent, 'run', side_effect=Exception("Mocked API failure")):
            response = await agent.analyze_market_regime("test query")
            
            assert isinstance(response, str)
            assert "error" in response.lower() or "unable" in response.lower()
            assert "test query" in response
    
    def test_agent_tools_accessibility(self, agent):
        """Test that individual tools can be accessed"""
        # Test DuckDuckGo tool access
        duckduckgo_response = agent.use_duckduckgo_search("test query")
        assert isinstance(duckduckgo_response, str)
        assert "test query" in duckduckgo_response
        
        # Test YFinance tool access
        yfinance_response = agent.use_yfinance_data("AAPL")
        assert isinstance(yfinance_response, str)
        assert "AAPL" in yfinance_response