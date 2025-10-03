"""
Tests for the context packer and memory system.
"""

import pytest
from datetime import datetime
from src.memory.context_packer import ContextPacker, EpisodicMemory
from src.models import GameState, Turn, NPC, World, Scenario, OutcomeType, TurnStatus


class TestContextPacker:
    """Test cases for context packer."""
    
    def setup_method(self):
        """Set up test data."""
        self.context_packer = ContextPacker(token_limit=1000)
        
        # Create test world
        self.world = World(
            name="Test World",
            description="A test world for testing",
            atmosphere="Mysterious",
            key_locations=["Location 1", "Location 2"],
            factions=["Faction 1"],
            current_location="Starting Location"
        )
        
        # Create test NPC
        self.npc = NPC(
            name="Test NPC",
            description="A test character",
            personality="Friendly",
            background="Test background",
            current_mood="happy",
            resistance_level=0.5,
            relationship_with_player=0.0,
            goals=["Test goal"],
            fears=["Test fear"]
        )
        
        # Create test scenario
        self.scenario = Scenario(
            title="Test Scenario",
            description="A test scenario",
            current_dilemma="Test dilemma",
            stakes="Test stakes",
            environmental_factors=["Factor 1"]
        )
        
        # Create test game state
        self.game_state = GameState(
            game_id="test-game",
            world=self.world,
            max_turns=10
        )
    
    def test_pack_context_basic(self):
        """Test basic context packing."""
        context = self.context_packer.pack_context(self.game_state, 1)
        
        assert context.current_turn == 1
        assert context.total_turns == 0
        assert context.world_state["name"] == "Test World"
        assert context.token_count > 0
    
    def test_pack_context_with_turns(self):
        """Test context packing with turns."""
        # Add some turns to the game state
        turn1 = Turn(
            turn_number=1,
            status=TurnStatus.COMPLETED,
            scenario=self.scenario,
            npc=self.npc,
            outcome=OutcomeType.SUCCESS,
            outcome_description="Success!",
            consequences=["Consequence 1", "Consequence 2"]
        )
        
        turn2 = Turn(
            turn_number=2,
            status=TurnStatus.COMPLETED,
            scenario=self.scenario,
            npc=self.npc,
            outcome=OutcomeType.FAILURE,
            outcome_description="Failure!",
            consequences=["Consequence 3"]
        )
        
        self.game_state.turns = [turn1, turn2]
        
        context = self.context_packer.pack_context(self.game_state, 3)
        
        assert context.current_turn == 3
        assert context.total_turns == 2
        assert len(context.important_events) > 0
        assert len(context.npc_relationships) > 0
    
    def test_trim_context(self):
        """Test context trimming when over token limit."""
        # Create a context packer with very low token limit
        small_packer = ContextPacker(token_limit=100)
        
        # Add many turns to exceed token limit
        for i in range(10):
            turn = Turn(
                turn_number=i + 1,
                status=TurnStatus.COMPLETED,
                scenario=self.scenario,
                npc=self.npc,
                outcome=OutcomeType.SUCCESS,
                outcome_description=f"Turn {i + 1} outcome",
                consequences=[f"Consequence {i + 1}"]
            )
            self.game_state.turns.append(turn)
        
        context = small_packer.pack_context(self.game_state, 11)
        
        assert context.token_count <= 100
        assert len(context.important_events) <= 3  # Should be trimmed
        assert len(context.player_choices) <= 2  # Should be trimmed
    
    def test_get_conversation_summary(self):
        """Test conversation summary generation."""
        # Create turns with conversation history
        turn = Turn(
            turn_number=1,
            status=TurnStatus.COMPLETED,
            scenario=self.scenario,
            npc=self.npc
        )
        
        from src.models import ConversationMessage
        turn.conversation = [
            ConversationMessage(speaker="player", content="Hello there!"),
            ConversationMessage(speaker="npc", content="Hello to you too!"),
            ConversationMessage(speaker="player", content="How are you doing today?"),
            ConversationMessage(speaker="npc", content="I'm doing well, thank you!")
        ]
        
        summary = self.context_packer.get_conversation_summary([turn])
        
        assert "Turn 1" in summary
        assert "Player: Hello there!" in summary
        assert "Test NPC: Hello to you too!" in summary
    
    def test_get_npc_memory_summary(self):
        """Test NPC memory summary generation."""
        # Create turns with NPC interactions
        turn1 = Turn(
            turn_number=1,
            status=TurnStatus.COMPLETED,
            scenario=self.scenario,
            npc=self.npc,
            outcome=OutcomeType.SUCCESS,
            npc_reaction="Happy"
        )
        
        turn2 = Turn(
            turn_number=2,
            status=TurnStatus.COMPLETED,
            scenario=self.scenario,
            npc=self.npc,
            outcome=OutcomeType.FAILURE,
            npc_reaction="Disappointed"
        )
        
        summary = self.context_packer.get_npc_memory_summary("Test NPC", [turn1, turn2])
        
        assert "Test NPC" in summary
        assert "Turn 1" in summary
        assert "Turn 2" in summary
        assert "Success" in summary
        assert "Failure" in summary


class TestEpisodicMemory:
    """Test cases for episodic memory."""
    
    def setup_method(self):
        """Set up test data."""
        self.episodic_memory = EpisodicMemory()
        
        self.npc = NPC(
            name="Test NPC",
            description="A test character",
            personality="Friendly",
            background="Test background"
        )
        
        self.turn = Turn(
            turn_number=1,
            status=TurnStatus.COMPLETED,
            scenario=Scenario(
                title="Test Scenario",
                description="Test",
                current_dilemma="Test",
                stakes="Test"
            ),
            npc=self.npc,
            outcome=OutcomeType.SUCCESS,
            consequences=["Consequence 1"],
            npc_reaction="Happy"
        )
    
    def test_add_episode(self):
        """Test adding an episode to memory."""
        self.episodic_memory.add_episode(self.turn, "success")
        
        assert len(self.episodic_memory.memory_entries) == 1
        
        entry = self.episodic_memory.memory_entries[0]
        assert entry["turn_number"] == 1
        assert entry["npc_name"] == "Test NPC"
        assert entry["outcome"] == "success"
        assert entry["key_events"] == ["Consequence 1"]
        assert entry["npc_reaction"] == "Happy"
    
    def test_get_relevant_episodes(self):
        """Test getting relevant episodes for an NPC."""
        # Add multiple episodes
        self.episodic_memory.add_episode(self.turn, "success")
        
        turn2 = Turn(
            turn_number=2,
            status=TurnStatus.COMPLETED,
            scenario=self.turn.scenario,
            npc=self.npc,
            outcome=OutcomeType.FAILURE,
            consequences=["Consequence 2"],
            npc_reaction="Disappointed"
        )
        self.episodic_memory.add_episode(turn2, "failure")
        
        # Get episodes for the NPC
        episodes = self.episodic_memory.get_relevant_episodes("Test NPC", limit=5)
        
        assert len(episodes) == 2
        assert episodes[0]["outcome"] == "success"
        assert episodes[1]["outcome"] == "failure"
    
    def test_get_relationship_trend(self):
        """Test getting relationship trend."""
        # Add episodes with different relationship changes
        self.npc.relationship_with_player = 0.0
        self.episodic_memory.add_episode(self.turn, "success")
        
        self.npc.relationship_with_player = 0.3
        turn2 = Turn(
            turn_number=2,
            status=TurnStatus.COMPLETED,
            scenario=self.turn.scenario,
            npc=self.npc,
            outcome=OutcomeType.SUCCESS
        )
        self.episodic_memory.add_episode(turn2, "success")
        
        trend = self.episodic_memory.get_relationship_trend("Test NPC")
        assert trend == "improving"
    
    def test_get_outcome_patterns(self):
        """Test getting outcome patterns."""
        # Add episodes with different outcomes
        self.episodic_memory.add_episode(self.turn, "success")
        
        turn2 = Turn(
            turn_number=2,
            status=TurnStatus.COMPLETED,
            scenario=self.turn.scenario,
            npc=self.npc,
            outcome=OutcomeType.FAILURE
        )
        self.episodic_memory.add_episode(turn2, "failure")
        
        turn3 = Turn(
            turn_number=3,
            status=TurnStatus.COMPLETED,
            scenario=self.turn.scenario,
            npc=self.npc,
            outcome=OutcomeType.ALTERNATIVE
        )
        self.episodic_memory.add_episode(turn3, "alternative")
        
        patterns = self.episodic_memory.get_outcome_patterns("Test NPC")
        
        assert patterns["success"] == 1
        assert patterns["failure"] == 1
        assert patterns["alternative"] == 1
    
    def test_memory_limit(self):
        """Test memory entry limit."""
        # Add more episodes than the limit
        for i in range(60):  # More than max_entries (50)
            turn = Turn(
                turn_number=i + 1,
                status=TurnStatus.COMPLETED,
                scenario=self.turn.scenario,
                npc=self.npc,
                outcome=OutcomeType.SUCCESS
            )
            self.episodic_memory.add_episode(turn, "success")
        
        assert len(self.episodic_memory.memory_entries) == 50  # Should be limited
        assert self.episodic_memory.memory_entries[0]["turn_number"] == 11  # Oldest should be trimmed
