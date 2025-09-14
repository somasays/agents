"""
Enhanced Streamlit-Agent Interface Layer for Story 2
Handles direct connection between Streamlit UI and Agno Agent with enhanced streaming
Following PoC architecture: Direct integration (no FastAPI complexity)
"""

import streamlit as st
import asyncio
import time
from typing import AsyncIterator, Optional, Any, Dict, List
from datetime import datetime

from agents.market_regime_agent import MarketRegimeAgent


class StreamlitAgentInterface:
    """Enhanced interface layer between Streamlit and Market Regime Agent with streaming capability"""

    def __init__(self, agent: MarketRegimeAgent):
        """Initialize interface with agent connection"""
        self.agent = agent
        self.session_id = None
        self.conversation_history = []

    async def process_query(self, query: str) -> str:
        """Process query through agent asynchronously"""
        try:
            result = await self.agent.analyze_market_regime(query)
            # Sync conversation history with Streamlit session state
            await self._sync_conversation_memory(query, result)
            return result
        except Exception as e:
            return f"Error processing query: {str(e)}"

    async def stream_response(self, query: str, session_id: str = None) -> Dict[str, Any]:
        """
        Enhanced streaming response with timing measurement and memory synchronization
        AC1: <2s first token, AC5: <10s total response time
        """
        if session_id:
            self.session_id = session_id

        start_time = time.time()
        first_token_time = None
        full_response = ""
        chunks_received = 0

        try:
            # Create empty container for streaming updates
            container = st.empty()
            status_container = st.empty()

            with st.spinner("🔍 Analyzing market regime..."):
                status_container.info("🚀 Starting analysis...")

                # Stream response with timing measurement
                try:
                    async for chunk in self.agent.stream_analysis(query):
                        if first_token_time is None:
                            first_token_time = time.time() - start_time
                            first_token_seconds = first_token_time
                            status_container.info(f"✅ First token: {first_token_seconds:.2f}s")

                        full_response += chunk
                        chunks_received += 1

                        # Update streaming display
                        container.markdown(full_response + "▌")  # Add typing cursor

                        # Status update with progress
                        if chunks_received % 3 == 0:
                            status_container.info(f"📊 Analyzing... ({chunks_received} chunks received)")

                    # Remove typing cursor and finalize
                    container.markdown(full_response)
                except Exception as stream_error:
                    # Handle streaming errors gracefully
                    full_response = f"Streaming error occurred: {str(stream_error)}"
                    container.error(full_response)
                    raise stream_error

                total_time = time.time() - start_time

                # Performance validation
                performance_result = {
                    'success': True,
                    'response': full_response,
                    'timing': {
                        'first_token_seconds': first_token_time,
                        'total_seconds': total_time,
                        'chunks_received': chunks_received
                    },
                    'performance_validation': {
                        'first_token_under_2s': first_token_time < 2.0,
                        'total_under_10s': total_time < 10.0
                    }
                }

                # Show performance summary
                status_container.success(f"""
                ✅ Analysis Complete
                - First token: {first_token_time:.2f}s {'✅' if first_token_time < 2.0 else '❌'}
                - Total time: {total_time:.2f}s {'✅' if total_time < 10.0 else '❌'}
                - Chunks: {chunks_received}
                """)

                # Sync conversation memory
                await self._sync_conversation_memory(query, full_response)

                return performance_result

        except Exception as e:
            # Enhanced error handling with graceful degradation
            error_time = time.time() - start_time
            error_result = {
                'success': False,
                'response': None,
                'timing': {
                    'first_token_seconds': None,
                    'total_seconds': error_time,
                    'chunks_received': chunks_received
                },
                'error': {
                    'type': type(e).__name__,
                    'message': str(e),
                    'user_friendly': self._get_user_friendly_error(e)
                }
            }

            # Show user-friendly error message
            st.error(f"""
            ❌ Analysis Error: {error_result['error']['user_friendly']}

            **Technical Details:** {error_result['error']['message']}
            """)

            return error_result

    def _get_user_friendly_error(self, error: Exception) -> str:
        """Convert technical errors to user-friendly messages"""
        error_msg = str(error).lower()
        error_type = type(error).__name__.lower()

        # Check error type first, then message
        if 'timeout' in error_type or 'timeout' in error_msg:
            return "Network timeout occurred. Please check your connection and try again."
        elif 'database' in error_msg:
            return "Database connection issue. Please try again later."
        elif 'connection' in error_msg:
            return "Connection error occurred. Please check your network and try again."
        elif 'network' in error_msg:
            return "Network error occurred. Please check your internet connection."
        elif 'api key' in error_msg or 'authentication' in error_msg:
            return "Authentication error. Please verify API keys are configured."
        elif 'rate limit' in error_msg:
            return "API rate limit reached. Please wait a moment before trying again."
        else:
            return "Unable to complete analysis. Please try a different query or contact support."

    async def _sync_conversation_memory(self, query: str, response: str) -> None:
        """
        AC2: Memory synchronization between Streamlit session state and Agno's PostgreSQL
        """
        try:
            # Store in Streamlit session state
            if 'conversation_history' not in st.session_state:
                st.session_state.conversation_history = []

            conversation_entry = {
                'timestamp': datetime.now().isoformat(),
                'session_id': self.session_id or 'default',
                'query': query,
                'response': response,
                'role': 'user_query'
            }

            st.session_state.conversation_history.append(conversation_entry)

            # Sync with Agno's PostgreSQL memory if available
            if hasattr(self.agent, 'store_session_memory'):
                try:
                    await self.agent.store_session_memory(
                        session_id=self.session_id or 'default',
                        role='user',
                        content=query,
                        timestamp=datetime.now().isoformat()
                    )

                    await self.agent.store_session_memory(
                        session_id=self.session_id or 'default',
                        role='assistant',
                        content=response,
                        timestamp=datetime.now().isoformat()
                    )
                except Exception as e:
                    # Log but don't fail - graceful degradation
                    st.warning(f"Memory sync warning: {str(e)}")

        except Exception as e:
            # Graceful degradation for memory sync failures
            st.warning(f"Conversation history sync issue: {str(e)}")

    def get_conversation_history(self, session_id: str = None) -> List[Dict]:
        """Get conversation history from session state"""
        if session_id:
            return [
                entry for entry in st.session_state.get('conversation_history', [])
                if entry.get('session_id') == session_id
            ]
        return st.session_state.get('conversation_history', [])

    def clear_conversation_history(self, session_id: str = None) -> None:
        """Clear conversation history"""
        if session_id:
            st.session_state.conversation_history = [
                entry for entry in st.session_state.get('conversation_history', [])
                if entry.get('session_id') != session_id
            ]
        else:
            st.session_state.conversation_history = []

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