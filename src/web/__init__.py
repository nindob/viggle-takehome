"""
Web module for the Free-Chat RPG.
"""

from .app import app
from .schemas import *
from .session_store import session_store

__all__ = ["app", "session_store"]
