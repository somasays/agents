"""
Chat State Manager for Professional Chat Interface
Handles message persistence, conversation flow, and session state management
Following PoC architecture: Direct integration with Streamlit session state
"""

import streamlit as st
from typing import List, Dict, Any, Optional
import time


class ChatStateManager:
    """Manages chat conversation state and message persistence"""

    def __init__(self):
        """Initialize chat state manager"""
        self._initialize_session_state()

    def _initialize_session_state(self):
        """Initialize required session state variables"""
        try:
            if 'chat_messages' not in st.session_state:
                st.session_state.chat_messages = []

            if 'chat_scroll_position' not in st.session_state:
                st.session_state.chat_scroll_position = 0

            if 'chat_last_message_id' not in st.session_state:
                st.session_state.chat_last_message_id = 0
        except AttributeError:
            # Handle testing scenario where st.session_state might be mocked
            pass

    def add_message(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Add a message to the conversation

        Args:
            role: Message role ('user' or 'assistant')
            content: Message content
            metadata: Optional metadata for the message

        Returns:
            Message ID
        """
        message_id = f"msg_{st.session_state.chat_last_message_id + 1}"

        message = {
            'id': message_id,
            'role': role,
            'content': content,
            'timestamp': time.time(),
            'metadata': metadata or {}
        }

        st.session_state.chat_messages.append(message)
        st.session_state.chat_last_message_id += 1
        st.session_state.chat_scroll_position = len(st.session_state.chat_messages)

        return message_id

    def get_messages(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get messages from conversation

        Args:
            limit: Optional limit on number of messages to return

        Returns:
            List of messages
        """
        messages = st.session_state.chat_messages
        if limit:
            return messages[-limit:]
        return messages

    def get_last_message(self, role: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Get the last message, optionally filtered by role

        Args:
            role: Optional role to filter by

        Returns:
            Last message or None
        """
        messages = st.session_state.chat_messages
        if not messages:
            return None

        if role:
            # Find last message with specified role
            for msg in reversed(messages):
                if msg['role'] == role:
                    return msg
            return None

        return messages[-1]

    def clear_conversation(self):
        """Clear the conversation history"""
        st.session_state.chat_messages = []
        st.session_state.chat_scroll_position = 0
        st.session_state.chat_last_message_id = 0

    def get_conversation_context(self, context_length: int = 10) -> str:
        """
        Get formatted conversation context for agent processing

        Args:
            context_length: Number of recent messages to include

        Returns:
            Formatted conversation context
        """
        messages = self.get_messages(limit=context_length)

        if not messages:
            return ""

        context_lines = []
        for msg in messages:
            role_display = "User" if msg['role'] == 'user' else "Assistant"
            context_lines.append(f"{role_display}: {msg['content']}")

        return "\n".join(context_lines)

    def update_scroll_position(self, position: int):
        """
        Update scroll position

        Args:
            position: New scroll position
        """
        st.session_state.chat_scroll_position = position

    def get_scroll_position(self) -> int:
        """
        Get current scroll position

        Returns:
            Current scroll position
        """
        return st.session_state.chat_scroll_position

    def has_messages(self) -> bool:
        """
        Check if conversation has any messages

        Returns:
            True if messages exist
        """
        return len(st.session_state.chat_messages) > 0

    def get_message_count(self) -> int:
        """
        Get total number of messages

        Returns:
            Message count
        """
        return len(st.session_state.chat_messages)

    def get_conversation_summary(self) -> Dict[str, Any]:
        """
        Get conversation summary statistics

        Returns:
            Conversation summary
        """
        messages = st.session_state.chat_messages
        user_messages = [msg for msg in messages if msg['role'] == 'user']
        assistant_messages = [msg for msg in messages if msg['role'] == 'assistant']

        return {
            'total_messages': len(messages),
            'user_messages': len(user_messages),
            'assistant_messages': len(assistant_messages),
            'conversation_started': messages[0]['timestamp'] if messages else None,
            'last_activity': messages[-1]['timestamp'] if messages else None,
            'scroll_position': st.session_state.chat_scroll_position
        }