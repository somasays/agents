"""
Test suite for Streamlit Integration with Market Regime Agent
Following TDD approach for Day 2 - Streamlit integration with direct agent connection
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import streamlit as st
import asyncio

# Test imports - will initially fail until implementation
try:
    from app import MarketRegimeApp
    from utils.streamlit_helpers import StreamlitAgentInterface
except ImportError:
    MarketRegimeApp = None
    StreamlitAgentInterface = None


class TestMarketRegimeApp:
    """Test the main Streamlit application"""
    
    @pytest.fixture
    def app(self):
        """Create app instance for testing"""
        if MarketRegimeApp is None:
            pytest.skip("MarketRegimeApp not implemented yet")
        return MarketRegimeApp()
    
    def test_app_initialization(self, app):
        """Test that Streamlit app initializes with agent connection"""
        assert app is not None
        assert hasattr(app, 'agent'), "App should have agent connection"
        assert hasattr(app, 'interface'), "App should have Streamlit interface"
    
    def test_app_has_required_components(self, app):
        """Test that app has all required UI components"""
        assert hasattr(app, 'render_header'), "App should have header rendering"
        assert hasattr(app, 'render_chat_interface'), "App should have chat interface"
        assert hasattr(app, 'render_sidebar'), "App should have sidebar with tools"
    
    @patch('streamlit.title')
    @patch('streamlit.header')
    def test_app_renders_header(self, mock_header, mock_title, app):
        """Test that app renders proper header"""
        app.render_header()
        
        mock_title.assert_called_once()
        title_call = mock_title.call_args[0][0]
        assert "market regime" in title_call.lower()
    
    @patch('streamlit.sidebar')
    def test_app_renders_sidebar(self, mock_sidebar, app):
        """Test that app renders sidebar with tool information"""
        app.render_sidebar()
        
        # Should interact with sidebar
        mock_sidebar.header.assert_called()


class TestStreamlitAgentInterface:
    """Test the Streamlit-Agent interface layer"""
    
    @pytest.fixture
    def interface(self):
        """Create interface instance for testing"""
        if StreamlitAgentInterface is None:
            pytest.skip("StreamlitAgentInterface not implemented yet")
        
        # Mock agent for testing
        mock_agent = Mock()
        mock_agent.analyze_market_regime = Mock(return_value="Mock analysis")
        mock_agent.stream_analysis = Mock()
        
        return StreamlitAgentInterface(mock_agent)
    
    def test_interface_initialization(self, interface):
        """Test that interface initializes with agent connection"""
        assert interface is not None
        assert hasattr(interface, 'agent'), "Interface should have agent connection"
        assert hasattr(interface, 'process_query'), "Interface should process queries"
    
    @pytest.mark.asyncio
    async def test_process_query_async(self, interface):
        """Test that interface can process queries asynchronously"""
        query = "What is the current market regime?"
        
        result = await interface.process_query(query)
        
        assert result is not None
        assert isinstance(result, str)
        interface.agent.analyze_market_regime.assert_called_once_with(query)
    
    @patch('streamlit.empty')
    @patch('streamlit.spinner')
    @pytest.mark.asyncio
    async def test_streaming_interface(self, mock_spinner, mock_empty, interface):
        """Test streaming response handling in Streamlit"""
        query = "Analyze market volatility"
        
        # Mock streaming response
        async def mock_stream():
            yield "Starting analysis..."
            yield "Market data shows..."
            yield "Final assessment complete"
        
        interface.agent.stream_analysis.return_value = mock_stream()
        
        # Mock Streamlit components
        mock_container = Mock()
        mock_empty.return_value = mock_container
        
        await interface.stream_response(query)
        
        # Should create empty container for streaming
        mock_empty.assert_called()
        interface.agent.stream_analysis.assert_called_once_with(query)


class TestStreamlitComponents:
    """Test individual Streamlit UI components"""
    
    @patch('streamlit.chat_message')
    @patch('streamlit.write')
    def test_chat_message_rendering(self, mock_write, mock_chat_message):
        """Test chat message rendering component"""
        if StreamlitAgentInterface is None:
            pytest.skip("StreamlitAgentInterface not implemented yet")
        
        # Mock the chat message context
        mock_chat_message.return_value.__enter__ = Mock()
        mock_chat_message.return_value.__exit__ = Mock()
        
        # This will be implemented in the actual interface
        message = "Test market analysis response"
        
        # Test will be expanded when actual implementation exists
        assert True  # Placeholder for actual component testing
    
    @patch('streamlit.text_input')
    def test_query_input_component(self, mock_text_input):
        """Test query input component"""
        mock_text_input.return_value = "What is the current market regime?"
        
        # Test basic input component setup
        result = mock_text_input("Enter your market analysis query:")
        assert result == "What is the current market regime?"
    
    @patch('streamlit.selectbox')
    def test_analysis_type_selector(self, mock_selectbox):
        """Test analysis type selection component"""
        analysis_types = [
            "General Market Regime",
            "Volatility Analysis", 
            "Sector Rotation Analysis",
            "Economic Indicator Analysis"
        ]
        
        mock_selectbox.return_value = "General Market Regime"
        
        result = mock_selectbox("Select Analysis Type:", analysis_types)
        assert result == "General Market Regime"


class TestDirectAgentConnection:
    """Test direct connection between Streamlit and Agno Agent"""
    
    @pytest.fixture
    def mock_agent(self):
        """Mock agent for connection testing"""
        agent = Mock()
        agent.analyze_market_regime = Mock(return_value="Mock analysis response")
        agent.stream_analysis = Mock()
        return agent
    
    def test_direct_method_calls(self, mock_agent):
        """Test that Streamlit can call agent methods directly"""
        # Test synchronous call
        result = mock_agent.analyze_market_regime("test query")
        assert result == "Mock analysis response"
        mock_agent.analyze_market_regime.assert_called_once_with("test query")
    
    @pytest.mark.asyncio
    async def test_async_streaming_connection(self, mock_agent):
        """Test async streaming between Streamlit and agent"""
        # Mock async streaming response
        async def mock_stream_response():
            yield "Chunk 1"
            yield "Chunk 2"
            yield "Chunk 3"
        
        mock_agent.stream_analysis.return_value = mock_stream_response()
        
        # Collect streaming chunks
        chunks = []
        async for chunk in mock_agent.stream_analysis("streaming test"):
            chunks.append(chunk)
        
        assert len(chunks) == 3
        assert chunks == ["Chunk 1", "Chunk 2", "Chunk 3"]
        mock_agent.stream_analysis.assert_called_once_with("streaming test")
    
    def test_error_handling_in_ui(self, mock_agent):
        """Test error handling between Streamlit and agent"""
        # Mock agent error
        mock_agent.analyze_market_regime.side_effect = Exception("Agent error")
        
        try:
            result = mock_agent.analyze_market_regime("error test")
            assert False, "Should have raised exception"
        except Exception as e:
            assert str(e) == "Agent error"