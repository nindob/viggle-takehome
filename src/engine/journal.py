"""
Journal system for tracking game history and providing insights.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..models import GameState, Turn, JournalEntry

logger = logging.getLogger(__name__)


class JournalSystem:
    """Manages game journal and provides insights."""
    
    def __init__(self):
        """Initialize the journal system."""
        self.max_entries = 100
        self.entries: List[JournalEntry] = []
    
    def add_turn_entry(self, turn: Turn, game_state: GameState) -> JournalEntry:
        """Add a journal entry for a completed turn."""
        try:
            # Generate entry title
            title = self._generate_entry_title(turn, game_state)
            
            # Generate summary
            summary = self._generate_entry_summary(turn, game_state)
            
            # Extract key events
            key_events = self._extract_key_events(turn, game_state)
            
            # Extract NPC interactions
            npc_interactions = self._extract_npc_interactions(turn, game_state)
            
            # Extract outcomes
            outcomes = self._extract_outcomes(turn, game_state)
            
            # Create journal entry
            entry = JournalEntry(
                turn_number=turn.turn_number,
                title=title,
                summary=summary,
                key_events=key_events,
                npc_interactions=npc_interactions,
                outcomes=outcomes,
                timestamp=datetime.now()
            )
            
            self.entries.append(entry)
            
            # Trim old entries if we exceed the limit
            if len(self.entries) > self.max_entries:
                self.entries = self.entries[-self.max_entries:]
            
            logger.info(f"Added journal entry for turn {turn.turn_number}")
            return entry
            
        except Exception as e:
            logger.error(f"Error adding journal entry: {e}")
            return JournalEntry(
                turn_number=turn.turn_number,
                title=f"Turn {turn.turn_number}",
                summary="An event occurred during this turn.",
                timestamp=datetime.now()
            )
    
    def _generate_entry_title(self, turn: Turn, game_state: GameState) -> str:
        """Generate a title for the journal entry."""
        if not turn.outcome:
            return f"Turn {turn.turn_number}: In Progress"
        
        outcome = turn.outcome.value
        npc_name = turn.npc.name if turn.npc else "Unknown"
        
        if outcome == "success":
            return f"Turn {turn.turn_number}: Success with {npc_name}"
        elif outcome == "failure":
            return f"Turn {turn.turn_number}: Failed with {npc_name}"
        else:
            return f"Turn {turn.turn_number}: Alternative Outcome with {npc_name}"
    
    def _generate_entry_summary(self, turn: Turn, game_state: GameState) -> str:
        """Generate a summary for the journal entry."""
        if not turn.scenario or not turn.npc:
            return "An interaction occurred during this turn."
        
        scenario_title = turn.scenario.title
        npc_name = turn.npc.name
        outcome = turn.outcome.value if turn.outcome else "incomplete"
        
        summary = f"In {scenario_title}, you interacted with {npc_name}. "
        
        if turn.outcome_description:
            summary += f"The outcome was {outcome}: {turn.outcome_description}"
        else:
            summary += f"The interaction resulted in a {outcome} outcome."
        
        return summary
    
    def _extract_key_events(self, turn: Turn, game_state: GameState) -> List[str]:
        """Extract key events from the turn."""
        events = []
        
        if turn.scenario:
            events.append(f"Encountered scenario: {turn.scenario.title}")
        
        if turn.npc:
            events.append(f"Met with {turn.npc.name}")
        
        if turn.conversation:
            # Extract key conversation points
            for msg in turn.conversation:
                if msg.speaker == "player" and len(msg.content) > 20:
                    events.append(f"Player said: {msg.content[:50]}...")
        
        if turn.outcome:
            events.append(f"Outcome: {turn.outcome.value}")
        
        if turn.consequences:
            events.extend([f"Consequence: {consequence}" for consequence in turn.consequences])
        
        return events
    
    def _extract_npc_interactions(self, turn: Turn, game_state: GameState) -> List[str]:
        """Extract NPC interaction details."""
        interactions = []
        
        if not turn.npc:
            return interactions
        
        npc = turn.npc
        interactions.append(f"Interacted with {npc.name}")
        interactions.append(f"NPC mood: {npc.current_mood}")
        interactions.append(f"Relationship level: {npc.relationship_with_player:.2f}")
        interactions.append(f"Resistance level: {npc.resistance_level:.2f}")
        
        if turn.npc_reaction:
            interactions.append(f"NPC reaction: {turn.npc_reaction}")
        
        return interactions
    
    def _extract_outcomes(self, turn: Turn, game_state: GameState) -> List[str]:
        """Extract outcome details."""
        outcomes = []
        
        if turn.outcome:
            outcomes.append(f"Turn outcome: {turn.outcome.value}")
        
        if turn.outcome_description:
            outcomes.append(f"Description: {turn.outcome_description}")
        
        if turn.consequences:
            outcomes.extend([f"Consequence: {consequence}" for consequence in turn.consequences])
        
        if turn.next_scenario_hint:
            outcomes.append(f"Next scenario hint: {turn.next_scenario_hint}")
        
        return outcomes
    
    def get_recent_entries(self, limit: int = 10) -> List[JournalEntry]:
        """Get recent journal entries."""
        return self.entries[-limit:] if self.entries else []
    
    def get_entries_by_turn_range(self, start_turn: int, end_turn: int) -> List[JournalEntry]:
        """Get journal entries within a turn range."""
        return [
            entry for entry in self.entries
            if start_turn <= entry.turn_number <= end_turn
        ]
    
    def get_entries_by_npc(self, npc_name: str) -> List[JournalEntry]:
        """Get journal entries involving a specific NPC."""
        return [
            entry for entry in self.entries
            if any(npc_name in interaction for interaction in entry.npc_interactions)
        ]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get journal statistics."""
        if not self.entries:
            return {
                "total_entries": 0,
                "total_turns": 0,
                "unique_npcs": 0,
                "success_rate": 0.0,
                "most_active_npc": None,
                "longest_summary": 0,
                "average_events_per_entry": 0.0
            }
        
        # Calculate statistics
        total_entries = len(self.entries)
        total_turns = max(entry.turn_number for entry in self.entries) if self.entries else 0
        
        # Count unique NPCs
        npc_names = set()
        for entry in self.entries:
            for interaction in entry.npc_interactions:
                if "Interacted with" in interaction:
                    npc_name = interaction.split("Interacted with ")[1]
                    npc_names.add(npc_name)
        
        # Calculate success rate
        success_count = sum(1 for entry in self.entries if "Success" in entry.title)
        success_rate = success_count / total_entries if total_entries > 0 else 0.0
        
        # Find most active NPC
        npc_interaction_counts = {}
        for entry in self.entries:
            for interaction in entry.npc_interactions:
                if "Interacted with" in interaction:
                    npc_name = interaction.split("Interacted with ")[1]
                    npc_interaction_counts[npc_name] = npc_interaction_counts.get(npc_name, 0) + 1
        
        most_active_npc = max(npc_interaction_counts.items(), key=lambda x: x[1])[0] if npc_interaction_counts else None
        
        # Calculate summary statistics
        longest_summary = max(len(entry.summary) for entry in self.entries) if self.entries else 0
        average_events = sum(len(entry.key_events) for entry in self.entries) / total_entries if total_entries > 0 else 0.0
        
        return {
            "total_entries": total_entries,
            "total_turns": total_turns,
            "unique_npcs": len(npc_names),
            "success_rate": success_rate,
            "most_active_npc": most_active_npc,
            "longest_summary": longest_summary,
            "average_events_per_entry": average_events
        }
    
    def search_entries(self, query: str) -> List[JournalEntry]:
        """Search journal entries by query."""
        query_lower = query.lower()
        matching_entries = []
        
        for entry in self.entries:
            # Search in title, summary, and key events
            if (query_lower in entry.title.lower() or
                query_lower in entry.summary.lower() or
                any(query_lower in event.lower() for event in entry.key_events) or
                any(query_lower in interaction.lower() for interaction in entry.npc_interactions)):
                matching_entries.append(entry)
        
        return matching_entries
    
    def export_journal(self, format: str = "json") -> str:
        """Export journal in specified format."""
        if format == "json":
            import json
            return json.dumps([entry.dict() for entry in self.entries], indent=2, default=str)
        elif format == "text":
            lines = []
            for entry in self.entries:
                lines.append(f"=== {entry.title} ===")
                lines.append(f"Turn: {entry.turn_number}")
                lines.append(f"Date: {entry.timestamp}")
                lines.append(f"Summary: {entry.summary}")
                lines.append("Key Events:")
                for event in entry.key_events:
                    lines.append(f"  - {event}")
                lines.append("NPC Interactions:")
                for interaction in entry.npc_interactions:
                    lines.append(f"  - {interaction}")
                lines.append("Outcomes:")
                for outcome in entry.outcomes:
                    lines.append(f"  - {outcome}")
                lines.append("")
            return "\n".join(lines)
        else:
            raise ValueError(f"Unsupported export format: {format}")


# Global journal system instance
journal_system = JournalSystem()
