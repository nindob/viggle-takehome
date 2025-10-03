"""
Tests for the core models.
"""

import pytest
from datetime import datetime
from src.models import (
    GameState, Turn, NPC, World, Scenario, 
    OutcomeType, TurnStatus, ConversationMessage
)


class TestModels:
    """Test cases for core models."""
    
    def test_npc_creation(self):
        """Test NPC model creation."""
        npc = NPC(
            name="Test NPC",
            description="A test character",
            personality="Friendly and helpful",
            background="Has a mysterious past",
            current_mood="happy",
            resistance_level=0.5,
            relationship_with_player=0.0,
            goals=["Help others", "Find truth"],
            fears=["Betrayal", "Loss"]
        )
        
        assert npc.name == "Test NPC"
        assert npc.resistance_level == 0.5
        assert npc.relationship_with_player == 0.0
        assert len(npc.goals) == 2
        assert len(npc.fears) == 2
    
    def test_world_creation(self):
        """Test World model creation."""
        world = World(
            name="Test World",
            description="A test world",
            atmosphere="Mysterious and dark",
            key_locations=["Location 1", "Location 2"],
            factions=["Faction 1", "Faction 2"],
            current_location="Starting Location"
        )
        
        assert world.name == "Test World"
        assert len(world.key_locations) == 2
        assert len(world.factions) == 2
    
    def test_scenario_creation(self):
        """Test Scenario model creation."""
        scenario = Scenario(
            title="Test Scenario",
            description="A test scenario",
            current_dilemma="What should the player do?",
            stakes="Everything is at risk",
            time_pressure="Time is running out",
            environmental_factors=["Factor 1", "Factor 2"]
        )
        
        assert scenario.title == "Test Scenario"
        assert scenario.current_dilemma == "What should the player do?"
        assert len(scenario.environmental_factors) == 2
    
    def test_turn_creation(self):
        """Test Turn model creation."""
        npc = NPC(
            name="Test NPC",
            description="A test character",
            personality="Friendly",
            background="Test background"
        )
        
        scenario = Scenario(
            title="Test Scenario",
            description="A test scenario",
            current_dilemma="Test dilemma",
            stakes="Test stakes"
        )
        
        turn = Turn(
            turn_number=1,
            status=TurnStatus.PENDING,
            scenario=scenario,
            npc=npc
        )
        
        assert turn.turn_number == 1
        assert turn.status == TurnStatus.PENDING
        assert turn.npc.name == "Test NPC"
        assert turn.scenario.title == "Test Scenario"
    
    def test_conversation_message(self):
        """Test ConversationMessage model creation."""
        message = ConversationMessage(
            speaker="player",
            content="Hello, NPC!",
            timestamp=datetime.now()
        )
        
        assert message.speaker == "player"
        assert message.content == "Hello, NPC!"
        assert isinstance(message.timestamp, datetime)
    
    def test_game_state_creation(self):
        """Test GameState model creation."""
        world = World(
            name="Test World",
            description="A test world",
            atmosphere="Test atmosphere"
        )
        
        game_state = GameState(
            game_id="test-game-123",
            world=world,
            max_turns=20
        )
        
        assert game_state.game_id == "test-game-123"
        assert game_state.world.name == "Test World"
        assert game_state.max_turns == 20
        assert game_state.current_turn == 1
        assert game_state.game_status == "active"
    
    def test_outcome_type_enum(self):
        """Test OutcomeType enum values."""
        assert OutcomeType.SUCCESS == "success"
        assert OutcomeType.FAILURE == "failure"
        assert OutcomeType.ALTERNATIVE == "alternative"
    
    def test_turn_status_enum(self):
        """Test TurnStatus enum values."""
        assert TurnStatus.PENDING == "pending"
        assert TurnStatus.IN_PROGRESS == "in_progress"
        assert TurnStatus.COMPLETED == "completed"
    
    def test_npc_relationship_bounds(self):
        """Test NPC relationship bounds validation."""
        # Test valid relationship values
        npc = NPC(
            name="Test NPC",
            description="Test",
            personality="Test",
            background="Test",
            relationship_with_player=0.5
        )
        assert npc.relationship_with_player == 0.5
        
        # Test boundary values
        npc.relationship_with_player = 1.0
        assert npc.relationship_with_player == 1.0
        
        npc.relationship_with_player = -1.0
        assert npc.relationship_with_player == -1.0
    
    def test_npc_resistance_bounds(self):
        """Test NPC resistance bounds validation."""
        # Test valid resistance values
        npc = NPC(
            name="Test NPC",
            description="Test",
            personality="Test",
            background="Test",
            resistance_level=0.5
        )
        assert npc.resistance_level == 0.5
        
        # Test boundary values
        npc.resistance_level = 1.0
        assert npc.resistance_level == 1.0
        
        npc.resistance_level = 0.0
        assert npc.resistance_level == 0.0
