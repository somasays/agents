"""
Memory Helper Utilities
Session management and memory validation utilities
"""

from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import uuid


class SessionManager:
    """Manages user sessions for memory persistence"""
    
    def __init__(self):
        """Initialize session manager"""
        self.sessions = {}  # In-memory session storage for PoC
    
    def create_session(self, user_id: str) -> str:
        """Create new session for user"""
        session_id = f"{user_id}_{uuid.uuid4()}"
        self.sessions[session_id] = {
            'user_id': user_id,
            'created_at': datetime.now(),
            'last_activity': datetime.now(),
            'active': True
        }
        return session_id
    
    def is_valid_session(self, session_id: str, check_expiry: bool = False) -> bool:
        """Check if session is valid"""
        if session_id not in self.sessions:
            return False
        
        session = self.sessions[session_id]
        if not session.get('active', False):
            return False
        
        if check_expiry:
            # Use get_session_last_activity to support mocking in tests
            last_activity = self.get_session_last_activity(session_id)
            if last_activity is None:
                return False
                
            expiry_hours = 24  # Sessions expire after 24 hours
            if datetime.now() - last_activity > timedelta(hours=expiry_hours):
                return False
        
        return True
    
    def update_session_activity(self, session_id: str) -> bool:
        """Update session last activity"""
        if session_id in self.sessions:
            self.sessions[session_id]['last_activity'] = datetime.now()
            return True
        return False
    
    def get_session_last_activity(self, session_id: str) -> Optional[datetime]:
        """Get last activity timestamp for session"""
        session = self.sessions.get(session_id)
        return session.get('last_activity') if session else None
    
    def get_user_sessions(self, user_id: str) -> List[str]:
        """Get all sessions for a user"""
        return [
            session_id for session_id, session_data in self.sessions.items()
            if session_data.get('user_id') == user_id and session_data.get('active', False)
        ]


class MemoryValidator:
    """Validates memory data integrity and accuracy"""
    
    def __init__(self):
        """Initialize memory validator"""
        pass
    
    def validate_conversation_memory(self, memory_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate conversation memory data"""
        errors = []
        
        # Check required fields (support both test format and actual format)
        user_query = memory_data.get('user_query') or memory_data.get('query')
        agent_response = memory_data.get('agent_response') or memory_data.get('response')
        
        if not user_query:
            errors.append("Missing or empty user_query")
        
        if not agent_response:
            errors.append("Missing or empty agent_response")
        
        if not memory_data.get('session_id'):
            errors.append("Missing session_id")
        
        # Validate timestamp
        timestamp = memory_data.get('timestamp')
        if timestamp:
            if not isinstance(timestamp, datetime):
                errors.append("Invalid timestamp format")
        else:
            errors.append("Missing timestamp")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
    
    def check_memory_completeness(self, session_memories: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check memory completeness for a session"""
        total_memories = len(session_memories)
        valid_memories = 0
        
        for memory in session_memories:
            validation = self.validate_conversation_memory(memory)
            if validation['valid']:
                valid_memories += 1
        
        missing_count = total_memories - valid_memories
        accuracy_score = valid_memories / total_memories if total_memories > 0 else 1.0
        
        return {
            'complete': accuracy_score >= 0.95,  # 95%+ requirement for AC3
            'missing_count': missing_count,
            'accuracy_score': accuracy_score,
            'total_memories': total_memories,
            'valid_memories': valid_memories
        }