"""
Memory Models for Market Regime Analysis Agent
Handles conversation and analysis memory storage/retrieval
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid


class ConversationMemory:
    """Model for conversation memory storage"""
    
    def __init__(self):
        self.conversations = {}  # In-memory storage for PoC
    
    def store_conversation(self, conversation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Store conversation in memory"""
        try:
            memory_id = str(uuid.uuid4())
            conversation_data['memory_id'] = memory_id
            self.conversations[memory_id] = conversation_data
            return {"success": True, "memory_id": memory_id}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_conversation(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve specific conversation"""
        return self.conversations.get(memory_id)
    
    def get_conversations_by_session(self, session_id: str) -> List[Dict[str, Any]]:
        """Get all conversations for a session"""
        return [
            conv for conv in self.conversations.values()
            if conv.get('session_id') == session_id
        ]


class AnalysisMemory:
    """Model for analysis result memory storage"""
    
    def __init__(self):
        self.analyses = {}  # In-memory storage for PoC
    
    def store_analysis(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Store analysis result"""
        try:
            analysis_id = str(uuid.uuid4())
            analysis_data['analysis_id'] = analysis_id
            analysis_data['stored_at'] = datetime.now()
            self.analyses[analysis_id] = analysis_data
            return {"success": True, "analysis_id": analysis_id}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_reasoning_chain(self, analysis_id: str) -> List[str]:
        """Get reasoning chain for specific analysis"""
        analysis = self.analyses.get(analysis_id)
        if analysis:
            return analysis.get('reasoning_chain', [])
        return []
    
    def get_analysis(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        """Get specific analysis by ID"""
        return self.analyses.get(analysis_id)