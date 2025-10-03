"""
Adaptive context packing for managing conversation history under token limits.
"""

import json
import logging
from typing import List, Dict, Any, Tuple
from datetime import datetime

from ..models import ConversationMessage, MemoryContext, GameState, Turn
from ..config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class ContextPacker:
    """Manages conversation context within token limits."""
    
    def __init__(self, token_limit: int = None):
        """Initialize the context packer."""
        self.token_limit = token_limit or settings.context_token_limit
        self.estimated_tokens_per_char = 0.25  # Rough estimate for token counting
    
    def pack_context(self, game_state: GameState, current_turn: int) -> MemoryContext:
        """Pack the most important context for the current turn."""
        context = MemoryContext(
            current_turn=current_turn,
            total_turns=len(game_state.turns),
            token_count=0
        )
        
        # Add world information (always include)
        context.world_state = {
            "name": game_state.world.name,
            "description": game_state.world.description,
            "atmosphere": game_state.world.atmosphere,
            "current_location": game_state.world.current_location
        }
        
        # Add important events from recent turns
        context.important_events = self._extract_important_events(game_state.turns)
        
        # Add NPC relationships
        context.npc_relationships = self._extract_npc_relationships(game_state.turns)
        
        # Add key player choices
        context.player_choices = self._extract_player_choices(game_state.turns)
        
        # Estimate token usage and trim if necessary
        context.token_count = self._estimate_tokens(context)
        
        if context.token_count > self.token_limit:
            context = self._trim_context(context)
        
        return context
    
    def _extract_important_events(self, turns: List[Turn]) -> List[str]:
        """Extract the most important events from game turns."""
        events = []
        
        for turn in turns[-5:]:  # Last 5 turns
            if turn.outcome:
                event = f"Turn {turn.turn_number}: {turn.outcome.value} - {turn.outcome_description}"
                events.append(event)
                
                # Add consequences
                for consequence in turn.consequences:
                    events.append(f"  Consequence: {consequence}")
        
        return events
    
    def _extract_npc_relationships(self, turns: List[Turn]) -> Dict[str, float]:
        """Extract NPC relationship scores."""
        relationships = {}
        
        for turn in turns:
            if turn.npc:
                npc_name = turn.npc.name
                if npc_name not in relationships:
                    relationships[npc_name] = turn.npc.relationship_with_player
                else:
                    # Average the relationship score
                    relationships[npc_name] = (relationships[npc_name] + turn.npc.relationship_with_player) / 2
        
        return relationships
    
    def _extract_player_choices(self, turns: List[Turn]) -> List[str]:
        """Extract key player choices from conversation history."""
        choices = []
        
        for turn in turns[-3:]:  # Last 3 turns
            for message in turn.conversation:
                if message.speaker == "player" and len(message.content) > 20:
                    # Truncate long messages
                    choice = message.content[:100] + "..." if len(message.content) > 100 else message.content
                    choices.append(f"Turn {turn.turn_number}: {choice}")
        
        return choices
    
    def _estimate_tokens(self, context: MemoryContext) -> int:
        """Estimate token count for the context."""
        context_str = json.dumps(context.dict(), indent=2)
        return int(len(context_str) * self.estimated_tokens_per_char)
    
    def _trim_context(self, context: MemoryContext) -> MemoryContext:
        """Trim context to fit within token limits."""
        # Start with the most recent and important information
        trimmed_context = MemoryContext(
            current_turn=context.current_turn,
            total_turns=context.total_turns,
            world_state=context.world_state,
            token_count=0
        )
        
        # Add recent events (most recent first)
        for event in reversed(context.important_events[-3:]):
            trimmed_context.important_events.append(event)
            if self._estimate_tokens(trimmed_context) > self.token_limit * 0.8:
                break
        
        # Add key NPC relationships
        for npc, relationship in context.npc_relationships.items():
            trimmed_context.npc_relationships[npc] = relationship
            if self._estimate_tokens(trimmed_context) > self.token_limit * 0.9:
                break
        
        # Add recent player choices
        for choice in reversed(context.player_choices[-2:]):
            trimmed_context.player_choices.append(choice)
            if self._estimate_tokens(trimmed_context) > self.token_limit:
                break
        
        trimmed_context.token_count = self._estimate_tokens(trimmed_context)
        return trimmed_context
    
    def get_conversation_summary(self, turns: List[Turn]) -> str:
        """Generate a summary of recent conversation history."""
        if not turns:
            return "No previous conversation."
        
        summary_parts = []
        
        for turn in turns[-3:]:  # Last 3 turns
            if turn.conversation:
                turn_summary = f"Turn {turn.turn_number}: "
                
                # Get the last few messages
                recent_messages = turn.conversation[-4:]
                for msg in recent_messages:
                    speaker = "Player" if msg.speaker == "player" else turn.npc.name
                    content = msg.content[:50] + "..." if len(msg.content) > 50 else msg.content
                    turn_summary += f"{speaker}: {content}; "
                
                summary_parts.append(turn_summary)
        
        return " ".join(summary_parts)
    
    def get_npc_memory_summary(self, npc_name: str, turns: List[Turn]) -> str:
        """Generate a summary of interactions with a specific NPC."""
        npc_turns = [turn for turn in turns if turn.npc and turn.npc.name == npc_name]
        
        if not npc_turns:
            return f"No previous interactions with {npc_name}."
        
        summary = f"Previous interactions with {npc_name}:\n"
        
        for turn in npc_turns[-2:]:  # Last 2 interactions
            summary += f"Turn {turn.turn_number}: "
            if turn.outcome:
                summary += f"Outcome: {turn.outcome.value}. "
            if turn.npc_reaction:
                summary += f"Reaction: {turn.npc_reaction}. "
            summary += "\n"
        
        return summary


class EpisodicMemory:
    """Manages episodic memory for long-term game state."""
    
    def __init__(self):
        """Initialize episodic memory."""
        self.memory_entries = []
        self.max_entries = 50
    
    def add_episode(self, turn: Turn, outcome: str):
        """Add a new episode to memory."""
        episode = {
            "turn_number": turn.turn_number,
            "timestamp": datetime.now(),
            "npc_name": turn.npc.name if turn.npc else "Unknown",
            "outcome": outcome,
            "key_events": turn.consequences,
            "npc_reaction": turn.npc_reaction,
            "relationship_change": turn.npc.relationship_with_player if turn.npc else 0.0
        }
        
        self.memory_entries.append(episode)
        
        # Trim old entries if we exceed the limit
        if len(self.memory_entries) > self.max_entries:
            self.memory_entries = self.memory_entries[-self.max_entries:]
    
    def get_relevant_episodes(self, npc_name: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get relevant episodes for a specific NPC."""
        relevant = [ep for ep in self.memory_entries if ep["npc_name"] == npc_name]
        return relevant[-limit:] if relevant else []
    
    def get_relationship_trend(self, npc_name: str) -> str:
        """Get the trend of relationship changes with an NPC."""
        episodes = self.get_relevant_episodes(npc_name, 10)
        
        if len(episodes) < 2:
            return "neutral"
        
        recent_relationship = episodes[-1]["relationship_change"]
        older_relationship = episodes[0]["relationship_change"]
        
        if recent_relationship > older_relationship + 0.2:
            return "improving"
        elif recent_relationship < older_relationship - 0.2:
            return "deteriorating"
        else:
            return "stable"
    
    def get_outcome_patterns(self, npc_name: str) -> Dict[str, int]:
        """Get patterns in outcomes with a specific NPC."""
        episodes = self.get_relevant_episodes(npc_name)
        patterns = {"success": 0, "failure": 0, "alternative": 0}
        
        for episode in episodes:
            outcome = episode["outcome"].lower()
            if outcome in patterns:
                patterns[outcome] += 1
        
        return patterns


# Global instances
context_packer = ContextPacker()
episodic_memory = EpisodicMemory()
