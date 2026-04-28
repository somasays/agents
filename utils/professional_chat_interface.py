"""
Professional Chat Interface Implementation
Core chat interface with st.chat_input(), proper positioning, and conversation flow
Following Issue #10 requirements and PoC architecture
"""

import streamlit as st
import asyncio
import time
from typing import Optional, Any
from agents.market_regime_agent import MarketRegimeAgent
from utils.chat_state_manager import ChatStateManager


class ProfessionalChatInterface:
    """Professional chat interface with all acceptance criteria implemented"""

    def __init__(self, agent: MarketRegimeAgent):
        """
        Initialize professional chat interface

        Args:
            agent: Market Regime Agent instance
        """
        self.agent = agent
        self.state_manager = ChatStateManager()

    def get_user_input(self) -> Optional[str]:
        """
        Get user input using st.chat_input (AC1: Enter Key Functionality)

        Returns:
            User input string or None if no input
        """
        # AC1: Use st.chat_input with placeholder parameter only (no help parameter)
        return st.chat_input(
            placeholder="Ask about market regime analysis...",
            key="professional_chat_input"
        )

    def render_chat_interface(self):
        """
        Render complete chat interface with proper positioning (AC2: Chat Input Position)
        """
        # Render chat container
        self._render_chat_container()

        # Chat input is automatically positioned at bottom by Streamlit
        # AC2: Input positioned at bottom of page

    def _render_chat_container(self):
        """Render chat message container"""
        # Display existing messages
        messages = self.state_manager.get_messages()

        for message in messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])

    def add_and_display_message(self, role: str, content: str, metadata: Optional[dict] = None):
        """
        Add and display a message in the chat interface

        Args:
            role: Message role ('user' or 'assistant')
            content: Message content
            metadata: Optional metadata
        """
        # Add message to state management
        message_id = self.state_manager.add_message(role, content, metadata)

        # Display the message
        with st.chat_message(role):
            st.write(content)

        # AC4: Auto-scrolling - Trigger rerun to scroll to latest message
        st.rerun()

    def process_user_input(self, user_input: str) -> str:
        """
        Process user input through agent with streaming

        Args:
            user_input: User query string

        Returns:
            Agent response
        """
        # Add user message to conversation (AC3: Natural Conversation Flow)
        self.add_and_display_message("user", user_input)

        # Process through agent
        response = self.process_query_sync(user_input)

        # Add assistant response to conversation
        self.add_and_display_message("assistant", response)

        return response

    async def process_query(self, query: str) -> str:
        """
        Process query through agent asynchronously

        Args:
            query: User query string

        Returns:
            Agent response
        """
        try:
            result = await self.agent.analyze_market_regime(query)
            return result
        except Exception as e:
            return f"Error processing query: {str(e)}"

    def process_query_sync(self, query: str) -> str:
        """
        Synchronous wrapper for query processing (Streamlit compatibility)

        Args:
            query: User query string

        Returns:
            Agent response
        """
        try:
            # Use asyncio to run async method in sync context
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self.process_query(query))
            loop.close()
            return result
        except Exception as e:
            return f"Error in sync processing: {str(e)}"

    def get_conversation_summary(self) -> dict:
        """
        Get conversation summary

        Returns:
            Conversation summary dictionary
        """
        return self.state_manager.get_conversation_summary()

    def clear_conversation(self):
        """Clear the conversation"""
        self.state_manager.clear_conversation()
        st.rerun()