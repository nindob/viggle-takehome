"""
Branching endings system for the Free-Chat RPG.
"""

import logging
from typing import Dict, List, Optional, Tuple
from enum import Enum

from ..models import GameState, OutcomeType, NPC

logger = logging.getLogger(__name__)


class EndingType(str, Enum):
    """Types of game endings."""
    VICTORY = "victory"
    PARTIAL_SUCCESS = "partial_success"
    NEUTRAL = "neutral"
    FAILURE = "failure"
    TRAGIC = "tragic"
    MYSTERIOUS = "mysterious"


class EndingCondition:
    """Represents a condition for triggering an ending."""
    
    def __init__(self, name: str, description: str, check_function):
        self.name = name
        self.description = description
        self.check_function = check_function
    
    def is_met(self, game_state: GameState) -> bool:
        """Check if this ending condition is met."""
        try:
            return self.check_function(game_state)
        except Exception as e:
            logger.error(f"Error checking ending condition {self.name}: {e}")
            return False


class EndingSystem:
    """Manages branching endings based on game state."""
    
    def __init__(self):
        """Initialize the ending system."""
        self.ending_conditions = self._initialize_ending_conditions()
        self.ending_templates = self._initialize_ending_templates()
    
    def _initialize_ending_conditions(self) -> List[EndingCondition]:
        """Initialize all ending conditions."""
        conditions = []
        
        # Victory conditions
        conditions.append(EndingCondition(
            name="persuasion_master",
            description="Achieved high persuasion success rate",
            check_function=lambda gs: gs.persuasion_successes >= gs.max_turns * 0.7
        ))
        
        conditions.append(EndingCondition(
            name="npc_ally",
            description="Formed strong alliances with NPCs",
            check_function=lambda gs: any(npc.relationship_with_player >= 0.8 for npc in gs.current_npcs)
        ))
        
        conditions.append(EndingCondition(
            name="secret_keeper",
            description="Discovered many secrets",
            check_function=lambda gs: len(gs.discovered_secrets) >= 5
        ))
        
        # Failure conditions
        conditions.append(EndingCondition(
            name="persuasion_failure",
            description="Failed most persuasion attempts",
            check_function=lambda gs: gs.persuasion_failures >= gs.max_turns * 0.6
        ))
        
        conditions.append(EndingCondition(
            name="npc_enemy",
            description="Made enemies of NPCs",
            check_function=lambda gs: any(npc.relationship_with_player <= -0.7 for npc in gs.current_npcs)
        ))
        
        conditions.append(EndingCondition(
            name="time_expired",
            description="Reached maximum turns without clear resolution",
            check_function=lambda gs: gs.current_turn >= gs.max_turns
        ))
        
        # Neutral conditions
        conditions.append(EndingCondition(
            name="balanced_outcomes",
            description="Mixed success and failure",
            check_function=lambda gs: abs(gs.persuasion_successes - gs.persuasion_failures) <= 2
        ))
        
        conditions.append(EndingCondition(
            name="alternative_path",
            description="Many alternative outcomes",
            check_function=lambda gs: gs.alternative_outcomes >= gs.max_turns * 0.5
        ))
        
        return conditions
    
    def _initialize_ending_templates(self) -> Dict[EndingType, List[str]]:
        """Initialize ending templates for each ending type."""
        return {
            EndingType.VICTORY: [
                "You have successfully navigated the challenges of {world_name}, earning the respect and trust of those around you. Your persuasive abilities have opened doors and created lasting alliances.",
                "Through careful negotiation and understanding, you have achieved your goals in {world_name}. The relationships you've built will serve you well in the future.",
                "Your mastery of persuasion has led to a triumphant conclusion in {world_name}. You leave with new allies, valuable knowledge, and a reputation for wisdom."
            ],
            EndingType.PARTIAL_SUCCESS: [
                "You have made significant progress in {world_name}, though not everything went as planned. Some doors remain closed, but new opportunities have emerged.",
                "Your journey through {world_name} has been a mix of triumphs and setbacks. While you haven't achieved all your goals, you've learned valuable lessons.",
                "The path through {world_name} has been challenging, but you've managed to secure some victories. The future remains uncertain, but hope persists."
            ],
            EndingType.NEUTRAL: [
                "Your time in {world_name} has been a journey of discovery. While you haven't achieved dramatic success or failure, you've gained valuable experience and insights.",
                "The events in {world_name} have unfolded in unexpected ways. You find yourself in a position of cautious optimism, with new possibilities on the horizon.",
                "Your adventure in {world_name} has been a complex tapestry of interactions. The outcome remains open-ended, with many paths still available."
            ],
            EndingType.FAILURE: [
                "Despite your efforts, the challenges of {world_name} have proven too great. Your persuasive attempts have failed, and you find yourself isolated and uncertain.",
                "The world of {world_name} has been unforgiving. Your inability to connect with others has left you in a difficult position, with few allies and many obstacles.",
                "Your journey through {world_name} has ended in disappointment. The relationships you sought to build have crumbled, and your goals remain unachieved."
            ],
            EndingType.TRAGIC: [
                "The events in {world_name} have taken a dark turn. Your actions, though well-intentioned, have led to unintended consequences that will haunt you.",
                "The world of {world_name} has revealed its harsh reality. Your attempts at persuasion have backfired, creating a situation worse than when you began.",
                "The path through {world_name} has led to tragedy. Despite your best efforts, the outcome is one of loss and regret."
            ],
            EndingType.MYSTERIOUS: [
                "The mysteries of {world_name} remain largely unsolved. Your journey has raised more questions than answers, leaving you with a sense of wonder and uncertainty.",
                "The world of {world_name} has proven to be more complex than you imagined. Your adventure ends with new mysteries to explore and secrets yet to be discovered.",
                "Your time in {world_name} has been a journey into the unknown. The true nature of your experiences remains enigmatic, with implications that extend beyond your current understanding."
            ]
        }
    
    def determine_ending(self, game_state: GameState) -> Tuple[EndingType, str, List[str]]:
        """Determine the appropriate ending for the game state."""
        met_conditions = [cond for cond in self.ending_conditions if cond.is_met(game_state)]
        
        if not met_conditions:
            # Default to neutral ending
            ending_type = EndingType.NEUTRAL
            reasons = ["No specific ending conditions were met"]
        else:
            # Determine ending type based on met conditions
            ending_type = self._classify_ending_type(met_conditions, game_state)
            reasons = [cond.description for cond in met_conditions]
        
        # Generate ending description
        ending_description = self._generate_ending_description(ending_type, game_state, reasons)
        
        return ending_type, ending_description, reasons
    
    def _classify_ending_type(self, met_conditions: List[EndingCondition], game_state: GameState) -> EndingType:
        """Classify the ending type based on met conditions."""
        condition_names = [cond.name for cond in met_conditions]
        
        # Check for victory conditions
        if any(name in condition_names for name in ["persuasion_master", "npc_ally", "secret_keeper"]):
            if len([name for name in condition_names if name in ["persuasion_master", "npc_ally", "secret_keeper"]]) >= 2:
                return EndingType.VICTORY
            else:
                return EndingType.PARTIAL_SUCCESS
        
        # Check for failure conditions
        if any(name in condition_names for name in ["persuasion_failure", "npc_enemy"]):
            if "npc_enemy" in condition_names and game_state.persuasion_failures >= game_state.max_turns * 0.8:
                return EndingType.TRAGIC
            else:
                return EndingType.FAILURE
        
        # Check for neutral conditions
        if any(name in condition_names for name in ["balanced_outcomes", "alternative_path"]):
            return EndingType.NEUTRAL
        
        # Check for time expiration
        if "time_expired" in condition_names:
            if game_state.alternative_outcomes >= game_state.max_turns * 0.6:
                return EndingType.MYSTERIOUS
            else:
                return EndingType.NEUTRAL
        
        return EndingType.NEUTRAL
    
    def _generate_ending_description(self, ending_type: EndingType, game_state: GameState, reasons: List[str]) -> str:
        """Generate the ending description."""
        templates = self.ending_templates[ending_type]
        
        # Select template based on game state
        template_index = hash(game_state.game_id) % len(templates)
        template = templates[template_index]
        
        # Replace placeholders
        description = template.format(
            world_name=game_state.world.name,
            player_name=game_state.player_name or "the player",
            turn_count=game_state.current_turn,
            success_count=game_state.persuasion_successes,
            failure_count=game_state.persuasion_failures
        )
        
        return description
    
    def get_ending_hints(self, game_state: GameState) -> List[str]:
        """Get hints about potential endings based on current game state."""
        hints = []
        
        # Check conditions that are close to being met
        for condition in self.ending_conditions:
            if not condition.is_met(game_state):
                # Check if condition is close to being met
                if condition.name == "persuasion_master":
                    success_rate = game_state.persuasion_successes / max(game_state.current_turn, 1)
                    if success_rate >= 0.6:
                        hints.append("You're close to becoming a persuasion master!")
                
                elif condition.name == "npc_ally":
                    max_relationship = max([npc.relationship_with_player for npc in game_state.current_npcs], default=0)
                    if max_relationship >= 0.6:
                        hints.append("You're building strong relationships with NPCs.")
                
                elif condition.name == "secret_keeper":
                    if len(game_state.discovered_secrets) >= 3:
                        hints.append("You're uncovering many secrets of this world.")
                
                elif condition.name == "persuasion_failure":
                    failure_rate = game_state.persuasion_failures / max(game_state.current_turn, 1)
                    if failure_rate >= 0.5:
                        hints.append("Your persuasion attempts are struggling.")
        
        return hints


# Global ending system instance
ending_system = EndingSystem()
