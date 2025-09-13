"""
Streamlit-Agent Interface Layer
Handles direct connection between Streamlit UI and Agno Agent
Following PoC architecture: Direct integration (no FastAPI complexity)
"""

import streamlit as st
import asyncio
from typing import AsyncIterator, Optional, Any

from agents.market_regime_agent import MarketRegimeAgent


class StreamlitAgentInterface:
    """Interface layer between Streamlit and Market Regime Agent"""
    
    def __init__(self, agent: MarketRegimeAgent):
        """Initialize interface with agent connection"""
        self.agent = agent
    
    async def process_query(self, query: str) -> str:
        """Process query through agent asynchronously"""
        try:
            result = await self.agent.analyze_market_regime(query)
            return result
        except Exception as e:
            return f"Error processing query: {str(e)}"
    
    async def stream_response(self, query: str) -> None:
        """Handle streaming response in Streamlit"""
        try:
            # Create empty container for streaming updates
            container = st.empty()
            full_response = ""
            
            with st.spinner("Analyzing market regime..."):
                async for chunk in self.agent.stream_analysis(query):
                    full_response += chunk + " "
                    container.write(full_response)
            
        except Exception as e:
            st.error(f"Streaming error: {str(e)}")
    
    def process_query_sync(self, query: str) -> str:
        """Synchronous wrapper for query processing (Streamlit compatibility)"""
        try:
            # Use asyncio to run async method in sync context
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self.process_query(query))
            loop.close()
            return result
        except Exception as e:
            return f"Error in sync processing: {str(e)}"