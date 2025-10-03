"""
Advanced analytics and insights for the Free-Chat RPG.
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict, Counter

from .models import GameState, Turn, OutcomeType

logger = logging.getLogger(__name__)


class GameAnalytics:
    """Advanced analytics system for game performance and player behavior."""

    def __init__(self):
        """Initialize the analytics system."""
        self.session_data: Dict[str, Dict] = {}
        self.global_stats = {
            "total_games": 0,
            "total_turns": 0,
            "avg_session_length": 0,
            "popular_settings": Counter(),
            "outcome_distribution": Counter(),
            "player_strategies": defaultdict(list)
        }

    def track_game_start(self, game_id: str, world_setting: str, player_name: Optional[str] = None):
        """Track when a new game starts."""
        self.session_data[game_id] = {
            "start_time": datetime.now(),
            "world_setting": world_setting,
            "player_name": player_name,
            "turns": [],
            "outcomes": [],
            "response_times": [],
            "npc_relationships": {},
            "persuasion_patterns": []
        }
        self.global_stats["total_games"] += 1
        self.global_stats["popular_settings"][world_setting] += 1

    def track_turn(self, game_id: str, turn: Turn, response_time: float, player_message: str):
        """Track detailed turn data for analytics."""
        if game_id not in self.session_data:
            return

        session = self.session_data[game_id]

        # Track turn data
        turn_data = {
            "turn_number": turn.turn_number,
            "player_message": player_message,
            "player_message_length": len(player_message.split()),
            "response_time": response_time,
            "outcome": turn.outcome.value if turn.outcome else None,
            "npc_name": turn.npc.name if turn.npc else None,
            "scenario_title": turn.scenario.title if turn.scenario else None,
            "timestamp": datetime.now()
        }

        session["turns"].append(turn_data)
        self.global_stats["total_turns"] += 1

        if turn.outcome:
            session["outcomes"].append(turn.outcome.value)
            self.global_stats["outcome_distribution"][turn.outcome.value] += 1

        session["response_times"].append(response_time)

        # Track NPC relationship changes
        if turn.npc:
            session["npc_relationships"][turn.npc.name] = turn.npc.relationship_with_player

        # Analyze persuasion patterns
        self._analyze_persuasion_pattern(session, player_message, turn.outcome)

    def _analyze_persuasion_pattern(self, session: Dict, message: str, outcome: Optional[OutcomeType]):
        """Analyze patterns in player persuasion attempts."""
        # Simple sentiment and strategy analysis
        message_lower = message.lower()

        strategy = "unknown"
        if any(word in message_lower for word in ["please", "help", "need", "ask"]):
            strategy = "appealing"
        elif any(word in message_lower for word in ["because", "reason", "logic", "makes sense"]):
            strategy = "logical"
        elif any(word in message_lower for word in ["threat", "or else", "better", "should"]):
            strategy = "assertive"
        elif any(word in message_lower for word in ["deal", "trade", "offer", "exchange"]):
            strategy = "bargaining"
        elif "?" in message:
            strategy = "questioning"

        session["persuasion_patterns"].append({
            "strategy": strategy,
            "outcome": outcome.value if outcome else None,
            "message_length": len(message.split())
        })

    def get_session_insights(self, game_id: str) -> Dict[str, Any]:
        """Get detailed insights for a specific game session."""
        if game_id not in self.session_data:
            return {}

        session = self.session_data[game_id]

        # Calculate session metrics
        avg_response_time = sum(session["response_times"]) / len(session["response_times"]) if session["response_times"] else 0

        outcome_counts = Counter(session["outcomes"])
        total_outcomes = sum(outcome_counts.values())

        strategy_effectiveness = defaultdict(list)
        for pattern in session["persuasion_patterns"]:
            if pattern["outcome"]:
                strategy_effectiveness[pattern["strategy"]].append(pattern["outcome"])

        # Calculate strategy success rates
        strategy_stats = {}
        for strategy, outcomes in strategy_effectiveness.items():
            success_rate = outcomes.count("success") / len(outcomes) if outcomes else 0
            strategy_stats[strategy] = {
                "success_rate": success_rate,
                "total_uses": len(outcomes),
                "most_common_outcome": Counter(outcomes).most_common(1)[0][0] if outcomes else None
            }

        return {
            "session_duration": (datetime.now() - session["start_time"]).total_seconds() / 60,  # minutes
            "total_turns": len(session["turns"]),
            "avg_response_time": avg_response_time,
            "outcome_distribution": dict(outcome_counts),
            "success_rate": outcome_counts["success"] / total_outcomes if total_outcomes else 0,
            "npc_relationships": session["npc_relationships"],
            "strategy_effectiveness": strategy_stats,
            "most_effective_strategy": max(strategy_stats.keys(), key=lambda k: strategy_stats[k]["success_rate"]) if strategy_stats else None
        }

    def get_global_insights(self) -> Dict[str, Any]:
        """Get global analytics across all games."""
        return {
            "total_games": self.global_stats["total_games"],
            "total_turns": self.global_stats["total_turns"],
            "popular_settings": dict(self.global_stats["popular_settings"].most_common(5)),
            "outcome_distribution": dict(self.global_stats["outcome_distribution"]),
            "avg_turns_per_game": self.global_stats["total_turns"] / self.global_stats["total_games"] if self.global_stats["total_games"] else 0
        }

    def cleanup_old_sessions(self, max_age_hours: int = 24):
        """Clean up old session data to prevent memory bloat."""
        cutoff = datetime.now() - timedelta(hours=max_age_hours)

        old_sessions = [
            game_id for game_id, session in self.session_data.items()
            if session["start_time"] < cutoff
        ]

        for game_id in old_sessions:
            del self.session_data[game_id]

        logger.info(f"Cleaned up {len(old_sessions)} old sessions")


# Global analytics instance
game_analytics = GameAnalytics()