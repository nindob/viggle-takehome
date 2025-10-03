"""
Game state reducer for managing state transitions and adaptive mechanics.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from ..models import GameState, Turn, NPC, OutcomeType
from ..memory import episodic_memory

logger = logging.getLogger(__name__)


class GameReducer:
    """Handles game state transitions and adaptive mechanics."""
    
    def __init__(self):
        """Initialize the game reducer."""
        self.adaptive_resistance_enabled = True
        self.relationship_decay_rate = 0.05  # How much relationships decay over time
        self.resistance_adaptation_rate = 0.1  # How quickly NPCs adapt resistance
    
    def process_turn_outcome(self, game_state: GameState, turn: Turn, outcome: OutcomeType) -> GameState:
        """Process the outcome of a turn and update game state accordingly."""
        try:
            # Update persuasion counters
            if outcome == OutcomeType.SUCCESS:
                game_state.persuasion_successes += 1
            elif outcome == OutcomeType.FAILURE:
                game_state.persuasion_failures += 1
            else:
                game_state.alternative_outcomes += 1
            
            # Update NPC relationships and resistance
            if self.adaptive_resistance_enabled:
                self._update_npc_adaptation(game_state, turn, outcome)
            
            # Update discovered secrets
            self._update_discovered_secrets(game_state, turn, outcome)
            
            # Update game log
            log_entry = f"Turn {turn.turn_number}: {outcome.value} - {turn.outcome_description}"
            game_state.game_log.append(log_entry)
            
            # Update last updated timestamp
            game_state.last_updated = datetime.now()
            
            return game_state
            
        except Exception as e:
            logger.error(f"Error processing turn outcome: {e}")
            return game_state
    
    def _update_npc_adaptation(self, game_state: GameState, turn: Turn, outcome: OutcomeType):
        """Update NPC adaptation based on interaction history."""
        if not turn.npc:
            return
        
        npc = turn.npc
        npc_name = npc.name
        
        # Get interaction history with this NPC
        npc_episodes = episodic_memory.get_relevant_episodes(npc_name, limit=10)
        
        # Calculate relationship change based on outcome
        relationship_change = self._calculate_relationship_change(outcome, npc_episodes)
        npc.relationship_with_player = max(-1.0, min(1.0, npc.relationship_with_player + relationship_change))
        
        # Update resistance level based on success rate
        success_rate = self._calculate_success_rate(npc_episodes)
        resistance_adjustment = self._calculate_resistance_adjustment(success_rate, outcome)
        npc.resistance_level = max(0.0, min(1.0, npc.resistance_level + resistance_adjustment))
        
        # Update mood based on relationship and recent outcomes
        npc.current_mood = self._update_npc_mood(npc, npc_episodes)
        
        # Update NPC in current NPCs list
        for i, current_npc in enumerate(game_state.current_npcs):
            if current_npc.name == npc_name:
                game_state.current_npcs[i] = npc
                break
        
        logger.info(f"Updated NPC {npc_name}: relationship={npc.relationship_with_player:.2f}, resistance={npc.resistance_level:.2f}, mood={npc.current_mood}")
    
    def _calculate_relationship_change(self, outcome: OutcomeType, npc_episodes: List[Dict[str, Any]]) -> float:
        """Calculate relationship change based on outcome and history."""
        base_changes = {
            OutcomeType.SUCCESS: 0.2,
            OutcomeType.FAILURE: -0.15,
            OutcomeType.ALTERNATIVE: 0.05
        }
        
        base_change = base_changes.get(outcome, 0.0)
        
        # Adjust based on recent relationship trend
        if npc_episodes:
            recent_relationship = npc_episodes[-1].get("relationship_change", 0.0)
            if recent_relationship > 0.5:  # NPC already likes player
                base_change *= 0.8  # Diminishing returns
            elif recent_relationship < -0.5:  # NPC dislikes player
                base_change *= 1.2  # Harder to improve, easier to worsen
        
        return base_change
    
    def _calculate_success_rate(self, npc_episodes: List[Dict[str, Any]]) -> float:
        """Calculate success rate against this NPC."""
        if not npc_episodes:
            return 0.5  # Neutral starting point
        
        successes = sum(1 for episode in npc_episodes if episode.get("outcome") == "success")
        total_interactions = len(npc_episodes)
        
        return successes / total_interactions if total_interactions > 0 else 0.5
    
    def _calculate_resistance_adjustment(self, success_rate: float, outcome: OutcomeType) -> float:
        """Calculate resistance adjustment based on success rate."""
        if outcome == OutcomeType.SUCCESS:
            # If player is successful, NPC becomes more resistant
            return self.resistance_adaptation_rate * (1 - success_rate)
        elif outcome == OutcomeType.FAILURE:
            # If player fails, NPC becomes less resistant (overconfidence)
            return -self.resistance_adaptation_rate * 0.5
        else:
            # Alternative outcomes don't change resistance much
            return 0.0
    
    def _update_npc_mood(self, npc: NPC, npc_episodes: List[Dict[str, Any]]) -> str:
        """Update NPC mood based on relationship and recent outcomes."""
        relationship = npc.relationship_with_player
        resistance = npc.resistance_level
        
        # Base mood from relationship
        if relationship > 0.5:
            base_mood = "friendly"
        elif relationship < -0.5:
            base_mood = "hostile"
        else:
            base_mood = "neutral"
        
        # Adjust based on resistance
        if resistance > 0.7:
            mood_modifier = "cautious"
        elif resistance < 0.3:
            mood_modifier = "open"
        else:
            mood_modifier = "guarded"
        
        # Combine base mood with modifier
        mood_combinations = {
            ("friendly", "open"): "enthusiastic",
            ("friendly", "guarded"): "warm",
            ("friendly", "cautious"): "careful",
            ("neutral", "open"): "curious",
            ("neutral", "guarded"): "neutral",
            ("neutral", "cautious"): "suspicious",
            ("hostile", "open"): "aggressive",
            ("hostile", "guarded"): "cold",
            ("hostile", "cautious"): "wary"
        }
        
        return mood_combinations.get((base_mood, mood_modifier), base_mood)
    
    def _update_discovered_secrets(self, game_state: GameState, turn: Turn, outcome: OutcomeType):
        """Update discovered secrets based on turn outcome."""
        if not turn.npc or outcome != OutcomeType.SUCCESS:
            return
        
        # Check if NPC revealed any secrets
        if turn.npc.secrets_known:
            for secret in turn.npc.secrets_known:
                if secret not in game_state.discovered_secrets:
                    game_state.discovered_secrets.append(secret)
                    logger.info(f"Discovered secret: {secret}")
    
    def apply_relationship_decay(self, game_state: GameState):
        """Apply relationship decay over time."""
        if not self.adaptive_resistance_enabled:
            return
        
        for npc in game_state.current_npcs:
            # Decay relationships towards neutral
            if npc.relationship_with_player > 0:
                npc.relationship_with_player = max(0, npc.relationship_with_player - self.relationship_decay_rate)
            elif npc.relationship_with_player < 0:
                npc.relationship_with_player = min(0, npc.relationship_with_player + self.relationship_decay_rate)
    
    def get_adaptive_hints(self, game_state: GameState, npc_name: str) -> List[str]:
        """Get hints about NPC adaptation for the player."""
        hints = []
        
        npc = None
        for current_npc in game_state.current_npcs:
            if current_npc.name == npc_name:
                npc = current_npc
                break
        
        if not npc:
            return hints
        
        # Get interaction history
        npc_episodes = episodic_memory.get_relevant_episodes(npc_name, limit=5)
        
        if not npc_episodes:
            return hints
        
        # Analyze patterns
        success_rate = self._calculate_success_rate(npc_episodes)
        relationship_trend = episodic_memory.get_relationship_trend(npc_name)
        
        # Generate hints based on patterns
        if success_rate > 0.7:
            hints.append(f"{npc_name} seems to be getting more resistant to your persuasion attempts.")
        elif success_rate < 0.3:
            hints.append(f"{npc_name} might be underestimating your persuasive abilities.")
        
        if relationship_trend == "improving":
            hints.append(f"Your relationship with {npc_name} is improving.")
        elif relationship_trend == "deteriorating":
            hints.append(f"Your relationship with {npc_name} is deteriorating.")
        
        if npc.resistance_level > 0.8:
            hints.append(f"{npc_name} is very cautious and resistant to persuasion.")
        elif npc.resistance_level < 0.3:
            hints.append(f"{npc_name} seems open and trusting.")
        
        return hints


# Global game reducer instance
game_reducer = GameReducer()
