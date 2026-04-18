"""In-memory session store for tracking API usage and user sessions."""

import uuid
from datetime import datetime, timedelta
from typing import Dict, Optional
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class Session:
    """Represents a user session."""
    
    def __init__(self, session_id: str, user_id: str):
        self.session_id = session_id
        self.user_id = user_id
        self.created_at = datetime.utcnow()
        self.last_activity = datetime.utcnow()
        self.request_count = 0
        self.requests_log: list = []
    
    def is_expired(self) -> bool:
        """Check if session has expired."""
        timeout = timedelta(minutes=settings.SESSION_TIMEOUT_MINUTES)
        return datetime.utcnow() - self.last_activity > timeout
    
    def update_activity(self):
        """Update last activity timestamp."""
        self.last_activity = datetime.utcnow()
    
    def log_request(self, endpoint: str, sector: Optional[str] = None):
        """Log a request to the session."""
        self.request_count += 1
        self.requests_log.append({
            "timestamp": datetime.utcnow(),
            "endpoint": endpoint,
            "sector": sector
        })


class SessionStore:
    """In-memory session storage."""
    
    def __init__(self):
        self._sessions: Dict[str, Session] = {}
        self._user_sessions: Dict[str, str] = {}  # user_id -> session_id mapping
    
    def create_session(self, user_id: str) -> str:
        """Create a new session for a user."""
        session_id = str(uuid.uuid4())
        session = Session(session_id, user_id)
        self._sessions[session_id] = session
        self._user_sessions[user_id] = session_id
        logger.info(f"Created session {session_id} for user {user_id}")
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Session]:
        """Get a session by ID."""
        session = self._sessions.get(session_id)
        if session and session.is_expired():
            self.delete_session(session_id)
            return None
        return session
    
    def get_user_session(self, user_id: str) -> Optional[Session]:
        """Get the current session for a user."""
        session_id = self._user_sessions.get(user_id)
        if not session_id:
            return None
        return self.get_session(session_id)
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        if session_id in self._sessions:
            session = self._sessions[session_id]
            del self._sessions[session_id]
            if session.user_id in self._user_sessions:
                del self._user_sessions[session.user_id]
            logger.info(f"Deleted session {session_id}")
            return True
        return False
    
    def cleanup_expired_sessions(self):
        """Remove all expired sessions."""
        expired = [sid for sid, session in self._sessions.items() if session.is_expired()]
        for sid in expired:
            self.delete_session(sid)
        if expired:
            logger.info(f"Cleaned up {len(expired)} expired sessions")
    
    def get_all_sessions(self) -> list:
        """Get all active sessions."""
        self.cleanup_expired_sessions()
        return list(self._sessions.values())


# Global session store instance
session_store = SessionStore()
