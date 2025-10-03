"""
Session management for the web API.
"""

import uuid
import logging
from typing import Dict, Optional
from datetime import datetime, timedelta
import asyncio

from ..models import GameState, GameSession
from ..config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class SessionStore:
    """In-memory session store with TTL support."""
    
    def __init__(self):
        """Initialize the session store."""
        self.sessions: Dict[str, GameSession] = {}
        self.cleanup_task: Optional[asyncio.Task] = None
        # Don't start cleanup task during initialization
        # It will be started when the FastAPI app starts
    
    def _start_cleanup_task(self):
        """Start the background cleanup task."""
        try:
            if self.cleanup_task is None or self.cleanup_task.done():
                self.cleanup_task = asyncio.create_task(self._cleanup_expired_sessions())
        except RuntimeError:
            # No event loop running yet, will start later
            pass
    
    async def _cleanup_expired_sessions(self):
        """Background task to clean up expired sessions."""
        while True:
            try:
                await asyncio.sleep(300)  # Run every 5 minutes
                self.cleanup_expired_games()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in session cleanup task: {e}")
    
    def create_session(self, game_state: GameState) -> str:
        """Create a new session for a game state."""
        session_id = str(uuid.uuid4())
        expires_at = datetime.now() + timedelta(seconds=settings.session_timeout)
        
        session = GameSession(
            session_id=session_id,
            game_state=game_state,
            expires_at=expires_at
        )
        
        self.sessions[session_id] = session
        logger.info(f"Created session {session_id} for game {game_state.game_id}")
        
        return session_id
    
    def get_session(self, session_id: str) -> Optional[GameSession]:
        """Get a session by ID."""
        session = self.sessions.get(session_id)
        
        if session is None:
            return None
        
        # Check if session is expired
        if session.expires_at and datetime.now() > session.expires_at:
            del self.sessions[session_id]
            logger.info(f"Session {session_id} expired and removed")
            return None
        
        # Update last activity
        session.last_activity = datetime.now()
        
        return session
    
    def update_session(self, session_id: str, game_state: GameState) -> bool:
        """Update a session with new game state."""
        session = self.sessions.get(session_id)
        
        if session is None:
            return False
        
        session.game_state = game_state
        session.last_activity = datetime.now()
        
        # Extend expiration time
        session.expires_at = datetime.now() + timedelta(seconds=settings.session_timeout)
        
        return True
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Deleted session {session_id}")
            return True
        return False
    
    def cleanup_expired_games(self):
        """Clean up expired sessions."""
        current_time = datetime.now()
        expired_sessions = []
        
        for session_id, session in self.sessions.items():
            if session.expires_at and current_time > session.expires_at:
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            del self.sessions[session_id]
            logger.info(f"Cleaned up expired session {session_id}")
        
        if expired_sessions:
            logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
    
    def get_session_count(self) -> int:
        """Get the number of active sessions."""
        return len(self.sessions)
    
    def get_session_info(self, session_id: str) -> Optional[Dict]:
        """Get session information."""
        session = self.sessions.get(session_id)
        
        if session is None:
            return None
        
        return {
            "session_id": session.session_id,
            "game_id": session.game_state.game_id,
            "created_at": session.created_at,
            "last_activity": session.last_activity,
            "expires_at": session.expires_at,
            "is_expired": session.expires_at and datetime.now() > session.expires_at
        }
    
    def extend_session(self, session_id: str, additional_seconds: int = None) -> bool:
        """Extend a session's expiration time."""
        session = self.sessions.get(session_id)
        
        if session is None:
            return False
        
        if additional_seconds is None:
            additional_seconds = settings.session_timeout
        
        session.expires_at = datetime.now() + timedelta(seconds=additional_seconds)
        session.last_activity = datetime.now()
        
        return True
    
    def get_all_sessions(self) -> Dict[str, Dict]:
        """Get information about all sessions."""
        return {
            session_id: self.get_session_info(session_id)
            for session_id in self.sessions.keys()
        }
    
    def shutdown(self):
        """Shutdown the session store."""
        if self.cleanup_task and not self.cleanup_task.done():
            self.cleanup_task.cancel()
        
        # Clear all sessions
        self.sessions.clear()
        logger.info("Session store shutdown complete")


# Global session store instance
session_store = SessionStore()
