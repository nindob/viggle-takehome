"""
Pydantic schemas for the web API.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

from ..models import OutcomeType, TurnStatus, GameState, Turn, NPC, World, Scenario


class GameStartRequest(BaseModel):
    """Request to start a new game."""
    world_setting: str = Field(..., description="The world setting for the game")
    player_name: Optional[str] = Field(None, description="Optional player name")


class GameStartResponse(BaseModel):
    """Response when starting a new game."""
    game_id: str
    session_id: str
    world: World
    initial_scenario: Scenario
    starting_npc: NPC
    game_hook: str
    message: str


class TurnRequest(BaseModel):
    """Request to process a turn."""
    player_message: str = Field(..., description="The player's message to the NPC")


class TurnResponse(BaseModel):
    """Response for a turn."""
    npc_response: str
    outcome: OutcomeType
    outcome_description: str
    consequences: List[str]
    npc_reaction: str
    next_scenario_hint: Optional[str] = None
    updated_npc: NPC
    game_continues: bool
    turn_number: int


class GameStateResponse(BaseModel):
    """Response for game state."""
    game_id: str
    world: World
    current_turn: int
    max_turns: int
    game_status: str
    current_scenario: Optional[Scenario] = None
    current_npc: Optional[NPC] = None
    conversation_history: List[Dict[str, str]] = Field(default_factory=list)
    persuasion_successes: int
    persuasion_failures: int
    alternative_outcomes: int
    game_log: List[str] = Field(default_factory=list)
    created_at: datetime
    last_updated: datetime


class ConversationMessage(BaseModel):
    """Individual conversation message."""
    speaker: str  # "player" or "npc"
    content: str
    timestamp: datetime
    emotional_tone: Optional[str] = None


class TurnInfo(BaseModel):
    """Information about a turn."""
    turn_number: int
    status: TurnStatus
    scenario: Scenario
    npc: NPC
    conversation: List[ConversationMessage]
    outcome: Optional[OutcomeType] = None
    outcome_description: Optional[str] = None
    consequences: List[str] = Field(default_factory=list)
    npc_reaction: Optional[str] = None
    next_scenario_hint: Optional[str] = None


class GameStatistics(BaseModel):
    """Game statistics."""
    game_id: str
    current_turn: int
    max_turns: int
    persuasion_successes: int
    persuasion_failures: int
    alternative_outcomes: int
    total_turns: int
    game_status: str
    ending_type: Optional[str] = None
    created_at: datetime
    last_updated: datetime


class EndingResponse(BaseModel):
    """Response for game ending."""
    ending_type: str
    ending_description: str
    reasons: List[str]
    final_statistics: GameStatistics


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None


class SessionInfo(BaseModel):
    """Session information."""
    session_id: str
    game_id: str
    created_at: datetime
    last_activity: datetime
    expires_at: Optional[datetime] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime
    version: str
    active_games: int
    uptime: float


class JournalEntry(BaseModel):
    """Journal entry."""
    turn_number: int
    title: str
    summary: str
    key_events: List[str] = Field(default_factory=list)
    npc_interactions: List[str] = Field(default_factory=list)
    outcomes: List[str] = Field(default_factory=list)
    timestamp: datetime


class JournalResponse(BaseModel):
    """Journal response."""
    entries: List[JournalEntry]
    total_entries: int


class NPCRelationship(BaseModel):
    """NPC relationship information."""
    npc_name: str
    relationship_score: float
    trend: str  # "improving", "deteriorating", "stable"
    interaction_count: int
    last_interaction: Optional[datetime] = None


class GameAnalytics(BaseModel):
    """Game analytics."""
    game_id: str
    total_play_time: float
    average_turn_duration: float
    persuasion_success_rate: float
    npc_relationships: List[NPCRelationship]
    most_used_words: List[str] = Field(default_factory=list)
    conversation_lengths: List[int] = Field(default_factory=list)
