"""
Core data models for the Free-Chat RPG game.
"""

from typing import Dict, List, Optional, Any, Literal
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class OutcomeType(str, Enum):
    """Types of persuasion outcomes."""
    SUCCESS = "success"
    FAILURE = "failure"
    ALTERNATIVE = "alternative"


class TurnStatus(str, Enum):
    """Status of a game turn."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class NPC(BaseModel):
    """Non-Player Character model."""
    name: str
    description: str
    personality: str
    background: str
    current_mood: str = "neutral"
    resistance_level: float = Field(default=0.5, ge=0.0, le=1.0)
    relationship_with_player: float = Field(default=0.0, ge=-1.0, le=1.0)
    secrets_known: List[str] = Field(default_factory=list)
    goals: List[str] = Field(default_factory=list)
    fears: List[str] = Field(default_factory=list)


class World(BaseModel):
    """Game world/setting model."""
    name: str
    description: str
    atmosphere: str
    key_locations: List[str] = Field(default_factory=list)
    factions: List[str] = Field(default_factory=list)
    current_location: str = ""


class Scenario(BaseModel):
    """Current scenario/encounter model."""
    title: str
    description: str
    current_dilemma: str
    stakes: str
    time_pressure: Optional[str] = None
    environmental_factors: List[str] = Field(default_factory=list)


class ConversationMessage(BaseModel):
    """Individual message in a conversation."""
    speaker: Literal["player", "npc"]
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    emotional_tone: Optional[str] = None


class Turn(BaseModel):
    """Single game turn model."""
    turn_number: int
    status: TurnStatus = TurnStatus.PENDING
    scenario: Scenario
    npc: NPC
    conversation: List[ConversationMessage] = Field(default_factory=list)
    outcome: Optional[OutcomeType] = None
    outcome_description: Optional[str] = None
    consequences: List[str] = Field(default_factory=list)
    npc_reaction: Optional[str] = None
    next_scenario_hint: Optional[str] = None


class GameState(BaseModel):
    """Complete game state model."""
    game_id: str
    world: World
    current_turn: int = 1
    max_turns: int = 20
    turns: List[Turn] = Field(default_factory=list)
    player_name: Optional[str] = None
    player_background: Optional[str] = None
    game_log: List[str] = Field(default_factory=list)
    persuasion_successes: int = 0
    persuasion_failures: int = 0
    alternative_outcomes: int = 0
    current_npcs: List[NPC] = Field(default_factory=list)
    discovered_secrets: List[str] = Field(default_factory=list)
    game_status: Literal["active", "completed", "failed"] = "active"
    ending_type: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime = Field(default_factory=datetime.now)


class LLMRequest(BaseModel):
    """Request model for LLM API calls."""
    prompt: str
    context: Dict[str, Any] = Field(default_factory=dict)
    max_tokens: int = 1000
    temperature: float = 0.7


class LLMResponse(BaseModel):
    """Response model from LLM API calls."""
    content: str
    usage: Optional[Dict[str, Any]] = None
    model: str = "gemini-2.0-flash-exp"
    timestamp: datetime = Field(default_factory=datetime.now)


class WorldSetupRequest(BaseModel):
    """Request for world setup generation."""
    world_setting: str
    player_preferences: Optional[Dict[str, Any]] = None


class WorldSetupResponse(BaseModel):
    """Response for world setup generation."""
    world: World
    initial_scenario: Scenario
    starting_npc: NPC
    game_hook: str


class TurnRequest(BaseModel):
    """Request for turn processing."""
    game_id: str
    player_message: str
    turn_number: int


class TurnResponse(BaseModel):
    """Response for turn processing."""
    npc_response: str
    outcome: OutcomeType
    outcome_description: str
    consequences: List[str]
    npc_reaction: str
    next_scenario_hint: Optional[str] = None
    updated_npc: NPC
    game_continues: bool


class GameSession(BaseModel):
    """Web session model for game state management."""
    session_id: str
    game_state: GameState
    created_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None


class MemoryContext(BaseModel):
    """Context for memory management."""
    current_turn: int
    total_turns: int
    important_events: List[str] = Field(default_factory=list)
    npc_relationships: Dict[str, float] = Field(default_factory=dict)
    player_choices: List[str] = Field(default_factory=list)
    world_state: Dict[str, Any] = Field(default_factory=dict)
    token_count: int = 0


class JournalEntry(BaseModel):
    """Journal entry for game history."""
    turn_number: int
    title: str
    summary: str
    key_events: List[str] = Field(default_factory=list)
    npc_interactions: List[str] = Field(default_factory=list)
    outcomes: List[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.now)


class GameConfig(BaseModel):
    """Game configuration model."""
    max_turns: int = 20
    context_token_limit: int = 8000
    session_timeout: int = 3600
    default_temperature: float = 0.7
    max_conversation_length: int = 10
    enable_adaptive_resistance: bool = True
    enable_branching_endings: bool = True
    enable_journal_system: bool = True
