"""
Real-time features for the Free-Chat RPG web interface.
"""

import asyncio
import json
import logging
from typing import Dict, Set
from datetime import datetime

logger = logging.getLogger(__name__)


class RealtimeManager:
    """Manages real-time features like typing indicators and live updates."""

    def __init__(self):
        """Initialize the real-time manager."""
        self.active_connections: Dict[str, Set[str]] = {}  # session_id -> set of connection_ids
        self.typing_indicators: Dict[str, datetime] = {}  # session_id -> last_typing_time

    async def add_connection(self, session_id: str, connection_id: str):
        """Add a new real-time connection."""
        if session_id not in self.active_connections:
            self.active_connections[session_id] = set()
        self.active_connections[session_id].add(connection_id)
        logger.info(f"Added connection {connection_id} for session {session_id}")

    async def remove_connection(self, session_id: str, connection_id: str):
        """Remove a real-time connection."""
        if session_id in self.active_connections:
            self.active_connections[session_id].discard(connection_id)
            if not self.active_connections[session_id]:
                del self.active_connections[session_id]
        logger.info(f"Removed connection {connection_id} for session {session_id}")

    async def broadcast_typing(self, session_id: str, is_typing: bool):
        """Broadcast typing indicator to all connections for a session."""
        if is_typing:
            self.typing_indicators[session_id] = datetime.now()
        elif session_id in self.typing_indicators:
            del self.typing_indicators[session_id]

        # In a real implementation, this would broadcast via WebSocket
        # For now, we just log the event
        logger.info(f"Broadcasting typing={is_typing} for session {session_id}")

    async def broadcast_turn_update(self, session_id: str, turn_data: Dict):
        """Broadcast turn completion to all connections."""
        # In a real implementation, this would broadcast via WebSocket
        logger.info(f"Broadcasting turn update for session {session_id}: {turn_data.get('outcome', 'unknown')}")

    def get_active_sessions(self) -> int:
        """Get count of active sessions."""
        return len(self.active_connections)

    def get_session_connections(self, session_id: str) -> int:
        """Get number of connections for a session."""
        return len(self.active_connections.get(session_id, set()))


# Global real-time manager instance
realtime_manager = RealtimeManager()