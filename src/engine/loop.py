"""
Core game loop for the Free-Chat RPG.
"""

import uuid
import logging
import time
from typing import Optional, Dict, Any
from datetime import datetime

from ..models import (
    GameState, Turn, TurnStatus, OutcomeType,
    WorldSetupResponse, TurnResponse, GameConfig
)
from ..llm import gemini_client
from ..memory import context_packer, episodic_memory
from ..memory.rag import context_rag
from ..config import get_settings
from ..analytics import game_analytics
from ..performance import performance_monitor, perf_monitor

logger = logging.getLogger(__name__)
settings = get_settings()


class GameEngine:
    """Core game engine managing the game loop and state."""
    
    def __init__(self, config: Optional[GameConfig] = None):
        """Initialize the game engine."""
        self.config = config or GameConfig()
        self.active_games: Dict[str, GameState] = {}
    
    @performance_monitor("create_new_game")
    async def create_new_game(self, world_setting: str, player_name: Optional[str] = None) -> GameState:
        """Create a new game with the specified world setting."""
        try:
            # Generate world setup using LLM
            world_setup = await gemini_client.generate_world_setup(world_setting)
            
            # Create game state
            game_id = str(uuid.uuid4())
            game_state = GameState(
                game_id=game_id,
                world=world_setup.world,
                max_turns=self.config.max_turns,
                player_name=player_name,
                current_npcs=[world_setup.starting_npc]
            )
            
            # Create initial turn
            initial_turn = Turn(
                turn_number=1,
                status=TurnStatus.PENDING,
                scenario=world_setup.initial_scenario,
                npc=world_setup.starting_npc
            )
            
            game_state.turns.append(initial_turn)
            game_state.game_log.append(f"Game started in {world_setup.world.name}")
            game_state.game_log.append(f"Initial scenario: {world_setup.initial_scenario.title}")
            
            # Store the game
            self.active_games[game_id] = game_state

            # Track analytics
            game_analytics.track_game_start(game_id, world_setting, player_name)

            logger.info(f"Created new game {game_id} with world setting: {world_setting}")
            return game_state
            
        except Exception as e:
            logger.error(f"Error creating new game: {e}")
            raise
    
    @performance_monitor("process_turn")
    async def process_turn(self, game_id: str, player_message: str) -> TurnResponse:
        """Process a player's turn and generate NPC response."""
        try:
            game_state = self.active_games.get(game_id)
            if not game_state:
                raise ValueError(f"Game {game_id} not found")
            
            if game_state.game_status != "active":
                raise ValueError(f"Game {game_id} is not active")
            
            current_turn = self._get_current_turn(game_state)
            if not current_turn:
                raise ValueError("No current turn found")
            
            # Add player message to conversation
            from ..models import ConversationMessage
            player_msg = ConversationMessage(
                speaker="player",
                content=player_message,
                timestamp=datetime.now()
            )
            current_turn.conversation.append(player_msg)
            current_turn.status = TurnStatus.IN_PROGRESS
            
            # Pack context for LLM using RAG
            rag_context = context_rag.retrieve_relevant_context(
                game_id,
                current_turn.scenario.title if current_turn.scenario else "",
                current_turn.npc.name if current_turn.npc else ""
            )

            # Use traditional context packer as fallback
            context = context_packer.pack_context(game_state, current_turn.turn_number)

            # Enhance context with RAG insights
            if rag_context:
                context.important_events.append(f"Context: {rag_context}")
            
            # Generate NPC response
            # Convert conversation history to JSON-serializable format
            conversation_dict = []
            for msg in current_turn.conversation:
                msg_dict = msg.dict()
                msg_dict['timestamp'] = msg_dict['timestamp'].isoformat()
                conversation_dict.append(msg_dict)

            # Track LLM generation time
            llm_start_time = time.time()
            turn_response = await gemini_client.generate_turn_response(
                player_message=player_message,
                current_scenario=current_turn.scenario.dict(),
                npc=current_turn.npc.dict(),
                conversation_history=conversation_dict,
                game_context=context.dict()
            )
            llm_duration = time.time() - llm_start_time
            
            # Add NPC response to conversation
            npc_msg = ConversationMessage(
                speaker="npc",
                content=turn_response.npc_response,
                timestamp=datetime.now()
            )
            current_turn.conversation.append(npc_msg)
            
            # Update turn with outcome
            current_turn.outcome = turn_response.outcome
            current_turn.outcome_description = turn_response.outcome_description
            current_turn.consequences = turn_response.consequences
            current_turn.npc_reaction = turn_response.npc_reaction
            current_turn.next_scenario_hint = turn_response.next_scenario_hint
            current_turn.status = TurnStatus.COMPLETED
            
            # Update game state
            self._update_game_state(game_state, turn_response)
            
            # Add to episodic memory
            episodic_memory.add_episode(current_turn, turn_response.outcome.value)

            # Store context in RAG system
            context_rag.store_turn_context(game_id, current_turn, turn_response.outcome)

            # Track analytics for this turn
            game_analytics.track_turn(game_id, current_turn, llm_duration, player_message)

            # Generate next scenario if game continues
            if turn_response.game_continues and game_state.current_turn < game_state.max_turns:
                await self._generate_next_turn(game_state, turn_response)

            logger.info(f"Processed turn {current_turn.turn_number} for game {game_id} in {llm_duration:.2f}s")
            return turn_response
            
        except Exception as e:
            logger.error(f"Error processing turn: {e}")
            raise
    
    def _get_current_turn(self, game_state: GameState) -> Optional[Turn]:
        """Get the current active turn."""
        for turn in reversed(game_state.turns):
            if turn.status in [TurnStatus.PENDING, TurnStatus.IN_PROGRESS]:
                return turn
        return None
    
    def _update_game_state(self, game_state: GameState, turn_response: TurnResponse):
        """Update game state based on turn outcome."""
        # Update persuasion counters
        if turn_response.outcome == OutcomeType.SUCCESS:
            game_state.persuasion_successes += 1
        elif turn_response.outcome == OutcomeType.FAILURE:
            game_state.persuasion_failures += 1
        else:
            game_state.alternative_outcomes += 1
        
        # Update NPC in current NPCs list
        for i, npc in enumerate(game_state.current_npcs):
            if npc.name == turn_response.updated_npc.name:
                game_state.current_npcs[i] = turn_response.updated_npc
                break
        
        # Add to game log
        log_entry = f"Turn {game_state.current_turn}: {turn_response.outcome.value} - {turn_response.outcome_description}"
        game_state.game_log.append(log_entry)
        
        # Update last updated timestamp
        game_state.last_updated = datetime.now()
    
    async def _generate_next_turn(self, game_state: GameState, previous_response: TurnResponse):
        """Generate the next turn scenario."""
        try:
            # Generate next scenario
            next_scenario_data = await gemini_client.generate_next_scenario(
                previous_outcome=previous_response.outcome_description,
                world=game_state.world.dict(),
                npc=previous_response.updated_npc.dict(),
                game_context={
                    "turn_number": game_state.current_turn,
                    "persuasion_successes": game_state.persuasion_successes,
                    "persuasion_failures": game_state.persuasion_failures,
                    "alternative_outcomes": game_state.alternative_outcomes
                }
            )
            
            # Create next turn
            from ..models import Scenario
            next_scenario = Scenario(**next_scenario_data)
            
            next_turn = Turn(
                turn_number=game_state.current_turn + 1,
                status=TurnStatus.PENDING,
                scenario=next_scenario,
                npc=previous_response.updated_npc
            )
            
            game_state.turns.append(next_turn)
            game_state.current_turn += 1
            
            logger.info(f"Generated next turn {next_turn.turn_number} for game {game_state.game_id}")
            
        except Exception as e:
            logger.error(f"Error generating next turn: {e}")
            # Mark game as failed if we can't generate next turn
            game_state.game_status = "failed"
    
    def get_game_state(self, game_id: str) -> Optional[GameState]:
        """Get the current game state."""
        return self.active_games.get(game_id)
    
    def end_game(self, game_id: str, ending_type: str = "completed"):
        """End the game with the specified ending type."""
        game_state = self.active_games.get(game_id)
        if game_state:
            game_state.game_status = "completed"
            game_state.ending_type = ending_type
            game_state.last_updated = datetime.now()
            
            # Add ending to game log
            game_state.game_log.append(f"Game ended: {ending_type}")
            
            logger.info(f"Ended game {game_id} with ending: {ending_type}")
    
    def cleanup_expired_games(self):
        """Clean up expired games."""
        current_time = datetime.now()
        expired_games = []
        
        for game_id, game_state in self.active_games.items():
            if game_state.game_status != "active":
                # Check if game has been inactive for more than session timeout
                time_diff = current_time - game_state.last_updated
                if time_diff.total_seconds() > settings.session_timeout:
                    expired_games.append(game_id)
        
        for game_id in expired_games:
            del self.active_games[game_id]
            logger.info(f"Cleaned up expired game {game_id}")
    
    def get_game_statistics(self, game_id: str) -> Dict[str, Any]:
        """Get statistics for a specific game."""
        game_state = self.active_games.get(game_id)
        if not game_state:
            return {}
        
        return {
            "game_id": game_id,
            "current_turn": game_state.current_turn,
            "max_turns": game_state.max_turns,
            "persuasion_successes": game_state.persuasion_successes,
            "persuasion_failures": game_state.persuasion_failures,
            "alternative_outcomes": game_state.alternative_outcomes,
            "total_turns": len(game_state.turns),
            "game_status": game_state.game_status,
            "ending_type": game_state.ending_type,
            "created_at": game_state.created_at.isoformat(),
            "last_updated": game_state.last_updated.isoformat()
        }


# Global game engine instance
game_engine = GameEngine()
