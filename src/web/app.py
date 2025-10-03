"""
FastAPI web application for the Free-Chat RPG.
"""

import logging
import time
from typing import Optional, List
from datetime import datetime

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi

from ..config import get_settings, validate_config
from ..engine import game_engine, ending_system
from ..models import GameState, TurnStatus
from .schemas import (
    GameStartRequest, GameStartResponse, TurnRequest, TurnResponse,
    GameStateResponse, GameStatistics, EndingResponse, ErrorResponse,
    SessionInfo, HealthResponse, JournalResponse, GameAnalytics
)
from .session_store import session_store
from ..analytics import game_analytics
from ..performance import perf_monitor
from ..text_optimizer import text_optimizer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title="Free-Chat RPG API",
    description="API for the Free-Chat RPG with Dynamic World Setting",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup time for health checks
startup_time = time.time()


@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    try:
        validate_config()
        # Start the session cleanup task
        session_store._start_cleanup_task()
        logger.info("Free-Chat RPG API started successfully")
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    session_store.shutdown()
    logger.info("Free-Chat RPG API shutdown complete")


# Dependency to get current session
async def get_current_session(session_id: str) -> GameState:
    """Get the current game session."""
    session = session_store.get_session(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found or expired"
        )
    return session.game_state


# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    uptime = time.time() - startup_time
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(),
        version="1.0.0",
        active_games=session_store.get_session_count(),
        uptime=uptime
    )


# Game management endpoints
@app.post("/api/game/start", response_model=GameStartResponse)
async def start_new_game(request: GameStartRequest):
    """Start a new game."""
    try:
        # Create new game
        game_state = await game_engine.create_new_game(
            world_setting=request.world_setting,
            player_name=request.player_name
        )
        
        # Create session
        session_id = session_store.create_session(game_state)
        
        # Get initial turn
        initial_turn = None
        for turn in game_state.turns:
            if turn.status == TurnStatus.PENDING:
                initial_turn = turn
                break
        
        if not initial_turn:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create initial turn"
            )
        
        # Return full text without optimization to show complete content
        return GameStartResponse(
            game_id=game_state.game_id,
            session_id=session_id,
            world=game_state.world,
            initial_scenario=initial_turn.scenario.dict(),
            starting_npc=initial_turn.npc.dict(),
            game_hook="Welcome to your adventure!",
            message=f"Game started successfully. Session ID: {session_id}"
        )
        
    except Exception as e:
        logger.error(f"Error starting new game: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start game: {str(e)}"
        )


@app.post("/api/game/{session_id}/turn", response_model=TurnResponse)
async def process_turn(session_id: str, request: TurnRequest):
    """Process a player's turn."""
    try:
        # Get game state
        game_state = await get_current_session(session_id)
        
        # Process turn
        turn_response = await game_engine.process_turn(
            game_state.game_id,
            request.player_message
        )
        
        # Update session
        updated_game_state = game_engine.get_game_state(game_state.game_id)
        if updated_game_state:
            session_store.update_session(session_id, updated_game_state)
        
        # Get current turn number
        current_turn = None
        for turn in reversed(updated_game_state.turns):
            if turn.status == TurnStatus.COMPLETED:
                current_turn = turn.turn_number
                break
        
        return TurnResponse(
            npc_response=turn_response.npc_response,
            outcome=turn_response.outcome,
            outcome_description=turn_response.outcome_description,
            consequences=turn_response.consequences,
            npc_reaction=turn_response.npc_reaction,
            next_scenario_hint=turn_response.next_scenario_hint,
            updated_npc=turn_response.updated_npc,
            game_continues=turn_response.game_continues,
            turn_number=current_turn or 1
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing turn: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process turn: {str(e)}"
        )


@app.get("/api/game/{session_id}/state", response_model=GameStateResponse)
async def get_game_state(session_id: str):
    """Get the current game state."""
    try:
        game_state = await get_current_session(session_id)
        
        # Get current turn
        current_turn = None
        for turn in reversed(game_state.turns):
            if turn.status in [TurnStatus.PENDING, TurnStatus.IN_PROGRESS, TurnStatus.COMPLETED]:
                current_turn = turn
                break
        
        # Build conversation history
        conversation_history = []
        if current_turn and current_turn.conversation:
            for msg in current_turn.conversation:
                conversation_history.append({
                    "speaker": msg.speaker,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat()
                })
        
        # Return full text without optimization to show complete content
        current_scenario_data = None
        current_npc_data = None

        if current_turn and current_turn.scenario:
            current_scenario_data = current_turn.scenario.dict()

        if current_turn and current_turn.npc:
            current_npc_data = current_turn.npc.dict()

        return GameStateResponse(
            game_id=game_state.game_id,
            world=game_state.world,
            current_turn=game_state.current_turn,
            max_turns=game_state.max_turns,
            game_status=game_state.game_status,
            current_scenario=current_scenario_data,
            current_npc=current_npc_data,
            conversation_history=conversation_history,
            persuasion_successes=game_state.persuasion_successes,
            persuasion_failures=game_state.persuasion_failures,
            alternative_outcomes=game_state.alternative_outcomes,
            game_log=game_state.game_log,
            created_at=game_state.created_at,
            last_updated=game_state.last_updated
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting game state: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get game state: {str(e)}"
        )


@app.get("/api/game/{session_id}/statistics", response_model=GameStatistics)
async def get_game_statistics(session_id: str):
    """Get game statistics."""
    try:
        game_state = await get_current_session(session_id)
        stats = game_engine.get_game_statistics(game_state.game_id)
        
        return GameStatistics(**stats)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting game statistics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get game statistics: {str(e)}"
        )


@app.post("/api/game/{session_id}/end", response_model=EndingResponse)
async def end_game(session_id: str):
    """End the current game and get the ending."""
    try:
        game_state = await get_current_session(session_id)
        
        # Determine ending
        ending_type, ending_description, reasons = ending_system.determine_ending(game_state)
        
        # End the game
        game_engine.end_game(game_state.game_id, ending_type.value)
        
        # Update session
        updated_game_state = game_engine.get_game_state(game_state.game_id)
        if updated_game_state:
            session_store.update_session(session_id, updated_game_state)
        
        # Get final statistics
        final_stats = game_engine.get_game_statistics(game_state.game_id)
        
        return EndingResponse(
            ending_type=ending_type.value,
            ending_description=ending_description,
            reasons=reasons,
            final_statistics=GameStatistics(**final_stats)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error ending game: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to end game: {str(e)}"
        )


@app.delete("/api/game/{session_id}")
async def delete_game(session_id: str):
    """Delete a game session."""
    try:
        success = session_store.delete_session(session_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        return {"message": "Game session deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting game session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete game session: {str(e)}"
        )


@app.get("/api/sessions", response_model=List[SessionInfo])
async def list_sessions():
    """List all active sessions."""
    try:
        sessions_info = session_store.get_all_sessions()
        sessions = []
        
        for session_id, info in sessions_info.items():
            if info and not info.get("is_expired", False):
                sessions.append(SessionInfo(
                    session_id=session_id,
                    game_id=info["game_id"],
                    created_at=info["created_at"],
                    last_activity=info["last_activity"],
                    expires_at=info["expires_at"]
                ))
        
        return sessions
        
    except Exception as e:
        logger.error(f"Error listing sessions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list sessions: {str(e)}"
        )


@app.get("/api/analytics/session/{session_id}")
async def get_session_analytics(session_id: str):
    """Get analytics for a specific session."""
    try:
        session = session_store.get_session(session_id)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )

        insights = game_analytics.get_session_insights(session.game_state.game_id)
        return insights

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session analytics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get session analytics: {str(e)}"
        )


@app.get("/api/analytics/global")
async def get_global_analytics():
    """Get global analytics across all games."""
    try:
        insights = game_analytics.get_global_insights()
        performance_stats = perf_monitor.get_metrics_summary()

        return {
            "game_analytics": insights,
            "performance_metrics": performance_stats,
            "active_sessions": session_store.get_session_count()
        }

    except Exception as e:
        logger.error(f"Error getting global analytics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get global analytics: {str(e)}"
        )


@app.get("/api/game/{session_id}/decision-analytics")
async def get_decision_analytics(session_id: str):
    """Get detailed decision analytics for a game session."""
    try:
        game_state = await get_current_session(session_id)

        # Build decision history from turns
        decision_history = []

        for i, turn in enumerate(game_state.turns):
            if turn.status.value == 'completed' and hasattr(turn, 'conversation') and turn.conversation:
                # Get player's choice from conversation
                player_choice = None
                for msg in turn.conversation:
                    if msg.speaker == 'player':
                        player_choice = msg.content
                        break

                if player_choice:
                    # Determine outcome based on turn data
                    outcome = 'alternative'  # Default
                    if hasattr(turn, 'outcome'):
                        outcome = turn.outcome.value if hasattr(turn.outcome, 'value') else str(turn.outcome)

                    # Calculate relationship changes
                    prev_relationship = 0.0
                    curr_relationship = turn.npc.relationship_with_player if turn.npc else 0.0
                    if i > 0:
                        prev_turn = game_state.turns[i-1]
                        prev_relationship = prev_turn.npc.relationship_with_player if prev_turn.npc else 0.0

                    # Get NPC mood changes
                    prev_mood = "Unknown"
                    curr_mood = turn.npc.current_mood if turn.npc else "Unknown"
                    if i > 0:
                        prev_turn = game_state.turns[i-1]
                        prev_mood = prev_turn.npc.current_mood if prev_turn.npc else "Unknown"

                    # Generate available options for this turn (mock data for historical analysis)
                    available_options = [
                        {
                            "choice": player_choice,
                            "predicted_outcome": outcome,
                            "relationship_change": curr_relationship - prev_relationship,
                            "success_probability": 60,
                            "consequences": ["Player's choice"],
                            "description": "The choice you made"
                        },
                        {
                            "choice": "Alternative option A",
                            "predicted_outcome": "alternative",
                            "relationship_change": 0.1,
                            "success_probability": 45,
                            "consequences": ["Safe choice"],
                            "description": "A safer alternative"
                        },
                        {
                            "choice": "Alternative option B",
                            "predicted_outcome": "failure" if outcome == "success" else "success",
                            "relationship_change": -0.1 if outcome == "success" else 0.2,
                            "success_probability": 30,
                            "consequences": ["Risky choice"],
                            "description": "A riskier approach"
                        }
                    ]

                    decision_entry = {
                        "turn_number": turn.turn_number,
                        "player_choice": player_choice,
                        "actual_outcome": outcome,
                        "relationship_before": prev_relationship,
                        "relationship_after": curr_relationship,
                        "npc_mood_before": prev_mood,
                        "npc_mood_after": curr_mood,
                        "scenario_title": turn.scenario.title if turn.scenario else "Unknown Scenario",
                        "available_options": available_options,
                        "chosen_option_index": 0  # Player chose the first option
                    }
                    decision_history.append(decision_entry)

        # Generate current predictions based on scenario and NPC state
        current_predictions = []
        current_turn_obj = None
        for turn in reversed(game_state.turns):
            if turn.status.value == 'pending':
                current_turn_obj = turn
                break

        if current_turn_obj and current_turn_obj.scenario:
            # Create mock predictions based on current state
            base_relationship = game_state.turns[-1].npc.relationship_with_player if game_state.turns and game_state.turns[-1].npc else 0.0
            npc_mood = game_state.turns[-1].npc.current_mood if game_state.turns and game_state.turns[-1].npc else "Unknown"

            # Mock decision options with predicted outcomes
            options = [
                {
                    "choice": "Aggressive approach",
                    "predicted_outcome": "success" if base_relationship > 0.3 else "failure",
                    "relationship_change": -0.1 if "angry" in npc_mood.lower() else 0.2,
                    "success_probability": max(20, min(80, int((base_relationship + 0.5) * 100))),
                    "consequences": ["High impact", "Risky"],
                    "description": "Bold and direct approach"
                },
                {
                    "choice": "Diplomatic approach",
                    "predicted_outcome": "alternative",
                    "relationship_change": 0.1,
                    "success_probability": max(40, min(70, int((base_relationship + 0.7) * 100))),
                    "consequences": ["Safe choice", "Steady progress"],
                    "description": "Careful and measured approach"
                },
                {
                    "choice": "Cautious approach",
                    "predicted_outcome": "failure" if base_relationship < -0.2 else "alternative",
                    "relationship_change": 0.0,
                    "success_probability": max(30, min(60, int((base_relationship + 0.6) * 100))),
                    "consequences": ["Low risk", "Minimal change"],
                    "description": "Safe but potentially ineffective"
                }
            ]
            current_predictions = options

        return {
            "decision_history": decision_history,
            "current_predictions": current_predictions,
            "overall_stats": {
                "total_turns": len([t for t in game_state.turns if t.status.value == 'completed']),
                "success_rate": game_state.persuasion_successes / max(1, game_state.persuasion_successes + game_state.persuasion_failures + game_state.alternative_outcomes),
                "avg_relationship_change": (game_state.turns[-1].npc.relationship_with_player if game_state.turns and game_state.turns[-1].npc else 0.0) / max(1, len(decision_history)),
                "dominant_strategy": "diplomatic"  # Could be calculated from decision history
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting decision analytics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get decision analytics: {str(e)}"
        )


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.detail,
            message=exc.detail,
            details={"status_code": exc.status_code}
        ).dict()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error="Internal server error",
            message="An unexpected error occurred",
            details={"exception": str(exc)}
        ).dict()
    )


# Custom OpenAPI schema
def custom_openapi():
    """Custom OpenAPI schema."""
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="Free-Chat RPG API",
        version="1.0.0",
        description="API for the Free-Chat RPG with Dynamic World Setting",
        routes=app.routes,
    )
    
    # Add custom tags
    openapi_schema["tags"] = [
        {"name": "Health", "description": "Health check endpoints"},
        {"name": "Game", "description": "Game management endpoints"},
        {"name": "Sessions", "description": "Session management endpoints"},
    ]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "src.web.app:app",
        host=settings.web_host,
        port=settings.web_port,
        reload=settings.web_debug,
        log_level="info"
    )
