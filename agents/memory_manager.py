"""
Agent Memory Manager
Handles memory persistence and cross-session accuracy for Market Regime Analysis Agent
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid
import asyncio
import logging

from models.memory import ConversationMemory, AnalysisMemory
from config.database import db_manager

logger = logging.getLogger(__name__)


class AgentMemoryManager:
    """Main memory management system for the agent"""
    
    def __init__(self, user_id: Optional[str] = None, session_id: Optional[str] = None):
        """Initialize memory manager with storage"""
        self.user_id = user_id or "default_user"
        self.session_id = session_id or str(uuid.uuid4())
        
        # Initialize storage (using in-memory for PoC, can be extended to PostgreSQL)
        self.conversation_memory = ConversationMemory()
        self.analysis_memory = AnalysisMemory()
        
        # Storage reference for database operations
        self.storage = db_manager
    
    async def store_conversation(self, conversation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Store conversation with async support"""
        try:
            # Add session and user context (only if not already provided)
            conversation_data.setdefault('session_id', self.session_id)
            conversation_data.setdefault('user_id', self.user_id)
            conversation_data.setdefault('timestamp', datetime.now())
            
            # Store in memory model
            result = self.conversation_memory.store_conversation(conversation_data)
            
            # For PoC: Also attempt database storage (optional)
            try:
                await self._store_to_database(conversation_data)
            except Exception as db_error:
                # PoC: Continue even if DB storage fails
                pass
            
            return result
            
        except Exception as e:
            return {"success": False, "error": f"Memory storage failed: {str(e)}"}
    
    async def get_conversation_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Retrieve conversation history for a session"""
        try:
            # Get from memory model first
            conversations = self.conversation_memory.get_conversations_by_session(session_id)
            
            # If empty, try fallback fetch (this supports mocking in tests)
            if not conversations:
                conversations = self._fetch_conversations(session_id)
            
            # Sort by timestamp
            conversations.sort(key=lambda x: x.get('timestamp', datetime.min))
            return conversations
            
        except Exception as e:
            # Return empty list on error for graceful degradation
            return []
    
    def _fetch_conversations(self, session_id: str) -> List[Dict[str, Any]]:
        """Fetch conversations from storage (sync method for mocking)"""
        # This would query the database in real implementation
        # For testing, return empty list
        return []
    
    async def _store_to_database(self, conversation_data: Dict[str, Any]) -> bool:
        """Store conversation to database (optional for PoC)"""
        try:
            # Insert into conversations table using metadata column for flexibility
            import json
            query = """
            INSERT INTO conversations (session_id, user_id, metadata)
            VALUES (%s, %s, %s)
            """
            
            # Store conversation data as JSON in metadata
            metadata = json.dumps({
                'user_query': conversation_data.get('user_query'),
                'agent_response': conversation_data.get('agent_response'),
                'timestamp': conversation_data.get('timestamp').isoformat() if conversation_data.get('timestamp') else None,
                'conversation_type': 'market_regime_analysis'
            })
            
            params = (
                conversation_data.get('session_id'),
                conversation_data.get('user_id'),
                metadata
            )
            
            await asyncio.to_thread(self.storage.execute_command, query, params)
            return True
            
        except Exception as e:
            # PoC: Don't fail if database storage fails
            logger.warning(f"Database storage failed: {e}")
            return False
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory statistics for monitoring"""
        return {
            'session_id': self.session_id,
            'user_id': self.user_id,
            'conversations_stored': len(self.conversation_memory.conversations),
            'analyses_stored': len(self.analysis_memory.analyses)
        }