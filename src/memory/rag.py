"""
Retrieval-Augmented Generation (RAG) system for intelligent context management.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from collections import defaultdict
import json
import re

from ..models import GameState, Turn, ConversationMessage, OutcomeType

logger = logging.getLogger(__name__)


class ContextRAG:
    """RAG system for intelligent context retrieval and management."""

    def __init__(self, max_context_tokens: int = 2000):
        """Initialize the RAG system."""
        self.max_context_tokens = max_context_tokens
        self.conversation_summaries: Dict[str, str] = {}
        self.important_facts: Dict[str, List[str]] = {}
        self.relationship_history: Dict[str, List[Dict]] = {}

    def extract_key_information(self, turn: Turn, outcome: OutcomeType) -> Dict[str, Any]:
        """Extract key information from a turn for storage."""
        key_info = {
            "turn_number": turn.turn_number,
            "npc_name": turn.npc.name if turn.npc else "Unknown",
            "scenario_title": turn.scenario.title if turn.scenario else "Unknown",
            "outcome": outcome.value,
            "timestamp": datetime.now().isoformat()
        }

        # Extract important dialogue snippets
        important_dialogue = []
        if turn.conversation:
            for msg in turn.conversation:
                # Look for key phrases that indicate important information
                if self._is_important_message(msg.content):
                    important_dialogue.append({
                        "speaker": msg.speaker,
                        "content": msg.content[:100] + "..." if len(msg.content) > 100 else msg.content
                    })

        key_info["important_dialogue"] = important_dialogue

        # Track relationship changes
        if turn.npc:
            key_info["relationship_change"] = {
                "npc": turn.npc.name,
                "new_level": turn.npc.relationship_with_player,
                "mood": turn.npc.current_mood
            }

        return key_info

    def _is_important_message(self, content: str) -> bool:
        """Determine if a message contains important information."""
        important_indicators = [
            "secret", "important", "remember", "key", "crucial",
            "never", "always", "promise", "swear", "trust",
            "betrayal", "ally", "enemy", "friend", "foe",
            "plan", "strategy", "goal", "mission", "quest",
            "information", "data", "knowledge", "truth", "lie"
        ]

        content_lower = content.lower()
        return any(indicator in content_lower for indicator in important_indicators)

    def store_turn_context(self, game_id: str, turn: Turn, outcome: OutcomeType):
        """Store context from a completed turn."""
        key_info = self.extract_key_information(turn, outcome)

        # Store important facts
        if game_id not in self.important_facts:
            self.important_facts[game_id] = []

        # Add key facts
        if key_info["important_dialogue"]:
            fact = f"Turn {turn.turn_number}: {outcome.value} with {key_info['npc_name']}"
            self.important_facts[game_id].append(fact)

        # Store relationship history
        if game_id not in self.relationship_history:
            self.relationship_history[game_id] = []

        if "relationship_change" in key_info:
            self.relationship_history[game_id].append(key_info["relationship_change"])

        # Generate conversation summary for this turn
        if turn.conversation:
            summary = self._summarize_conversation(turn.conversation, outcome)
            if game_id not in self.conversation_summaries:
                self.conversation_summaries[game_id] = ""

            self.conversation_summaries[game_id] += f" Turn {turn.turn_number}: {summary}"

    def _summarize_conversation(self, conversation: List[ConversationMessage], outcome: OutcomeType) -> str:
        """Create a brief summary of a conversation."""
        if not conversation:
            return "No conversation"

        player_messages = [msg.content for msg in conversation if msg.speaker == "player"]
        npc_messages = [msg.content for msg in conversation if msg.speaker == "npc"]

        # Create a very brief summary
        summary_parts = []

        if player_messages:
            # Find the main thrust of player's argument
            last_player_msg = player_messages[-1]
            if len(last_player_msg) > 50:
                last_player_msg = last_player_msg[:50] + "..."
            summary_parts.append(f"Player: {last_player_msg}")

        if npc_messages:
            last_npc_msg = npc_messages[-1]
            if len(last_npc_msg) > 50:
                last_npc_msg = last_npc_msg[:50] + "..."
            summary_parts.append(f"NPC: {last_npc_msg}")

        summary_parts.append(f"Result: {outcome.value}")

        return "; ".join(summary_parts)

    def retrieve_relevant_context(self, game_id: str, current_scenario: str, npc_name: str) -> str:
        """Retrieve the most relevant context for the current situation."""
        context_parts = []

        # Add conversation summary (condensed)
        if game_id in self.conversation_summaries:
            summary = self.conversation_summaries[game_id]
            # Keep only the most recent parts if too long
            if len(summary) > 500:
                summary_parts = summary.split("Turn ")[-3:]  # Last 3 turns
                summary = "Turn " + "Turn ".join(summary_parts)
            context_parts.append(f"Recent history: {summary}")

        # Add important facts
        if game_id in self.important_facts:
            recent_facts = self.important_facts[game_id][-3:]  # Last 3 important facts
            if recent_facts:
                context_parts.append(f"Key facts: {'; '.join(recent_facts)}")

        # Add relationship context for current NPC
        if game_id in self.relationship_history:
            npc_relationships = [
                rel for rel in self.relationship_history[game_id]
                if rel["npc"] == npc_name
            ]
            if npc_relationships:
                latest_rel = npc_relationships[-1]
                context_parts.append(f"Relationship with {npc_name}: {latest_rel['mood']}, level {latest_rel['new_level']:.1f}")

        # Combine and limit total context
        full_context = " | ".join(context_parts)

        # Estimate token count (rough approximation: 1 token ≈ 4 characters)
        estimated_tokens = len(full_context) // 4

        if estimated_tokens > self.max_context_tokens:
            # Truncate to fit within token limit
            char_limit = self.max_context_tokens * 4
            full_context = full_context[:char_limit] + "..."

        return full_context

    def get_context_stats(self, game_id: str) -> Dict[str, Any]:
        """Get statistics about stored context for a game."""
        return {
            "conversation_summary_length": len(self.conversation_summaries.get(game_id, "")),
            "important_facts_count": len(self.important_facts.get(game_id, [])),
            "relationship_entries": len(self.relationship_history.get(game_id, [])),
            "estimated_tokens": len(self.conversation_summaries.get(game_id, "")) // 4
        }

    def cleanup_old_context(self, game_id: str, max_turns_to_keep: int = 10):
        """Clean up old context to prevent memory bloat."""
        # Keep only recent conversation summaries
        if game_id in self.conversation_summaries:
            summary = self.conversation_summaries[game_id]
            turns = summary.split("Turn ")
            if len(turns) > max_turns_to_keep:
                recent_turns = turns[-max_turns_to_keep:]
                self.conversation_summaries[game_id] = "Turn " + "Turn ".join(recent_turns)

        # Keep only recent important facts
        if game_id in self.important_facts:
            self.important_facts[game_id] = self.important_facts[game_id][-max_turns_to_keep:]

        # Keep only recent relationship history
        if game_id in self.relationship_history:
            self.relationship_history[game_id] = self.relationship_history[game_id][-max_turns_to_keep:]


# Global RAG instance
context_rag = ContextRAG()