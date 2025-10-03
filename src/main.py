"""
Main entry point for the Free-Chat RPG console application.
"""

import asyncio
import logging
import sys
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from .config import get_settings, validate_config
from .engine import game_engine, ending_system
from .models import GameState, TurnStatus

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/game.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
console = Console()
app = typer.Typer()


class GameInterface:
    """Console interface for the Free-Chat RPG."""
    
    def __init__(self):
        """Initialize the game interface."""
        self.console = Console()
        self.current_game: Optional[GameState] = None
    
    def display_welcome(self):
        """Display welcome message."""
        welcome_text = Text()
        welcome_text.append("🎮 Free-Chat RPG with Dynamic World Setting 🎮\n", style="bold blue")
        welcome_text.append("Welcome to an immersive text-based RPG where your persuasion skills determine your fate!\n\n", style="white")
        welcome_text.append("In this game, you'll:\n", style="bold")
        welcome_text.append("• Engage in free-form conversations with NPCs\n", style="green")
        welcome_text.append("• Use persuasion to influence story outcomes\n", style="green")
        welcome_text.append("• Navigate branching narratives based on your choices\n", style="green")
        welcome_text.append("• Experience dynamic world generation powered by AI\n\n", style="green")
        welcome_text.append("Your words are your most powerful tool. Choose them wisely!", style="bold yellow")
        
        panel = Panel(welcome_text, title="Welcome", border_style="blue")
        self.console.print(panel)
    
    def display_world_setup(self, game_state: GameState):
        """Display the generated world setup."""
        world = game_state.world
        
        # World header
        world_header = Text()
        world_header.append(f"🌍 {world.name.upper()} 🌍\n", style="bold magenta")
        world_header.append(world.description, style="white")
        
        world_panel = Panel(world_header, title="World Setting", border_style="magenta")
        self.console.print(world_panel)
        
        # Atmosphere and locations
        info_table = Table(show_header=True, header_style="bold cyan")
        info_table.add_column("Aspect", style="cyan")
        info_table.add_column("Details", style="white")
        
        info_table.add_row("Atmosphere", world.atmosphere)
        info_table.add_row("Current Location", world.current_location)
        info_table.add_row("Key Locations", ", ".join(world.key_locations))
        if world.factions:
            info_table.add_row("Factions", ", ".join(world.factions))
        
        self.console.print(info_table)
    
    def display_scenario(self, turn):
        """Display the current scenario."""
        scenario = turn.scenario
        
        scenario_text = Text()
        scenario_text.append(f"📖 {scenario.title}\n", style="bold yellow")
        scenario_text.append(scenario.description, style="white")
        
        if scenario.current_dilemma:
            scenario_text.append(f"\n\n🎯 Current Dilemma:\n", style="bold red")
            scenario_text.append(scenario.current_dilemma, style="red")
        
        if scenario.stakes:
            scenario_text.append(f"\n\n⚖️ Stakes:\n", style="bold orange3")
            scenario_text.append(scenario.stakes, style="orange3")
        
        if scenario.time_pressure:
            scenario_text.append(f"\n\n⏰ Time Pressure:\n", style="bold red")
            scenario_text.append(scenario.time_pressure, style="red")
        
        if scenario.environmental_factors:
            scenario_text.append(f"\n\n🌪️ Environmental Factors:\n", style="bold blue")
            scenario_text.append(", ".join(scenario.environmental_factors), style="blue")
        
        scenario_panel = Panel(scenario_text, title="Current Scenario", border_style="yellow")
        self.console.print(scenario_panel)
    
    def display_npc(self, npc):
        """Display NPC information."""
        npc_text = Text()
        npc_text.append(f"👤 {npc.name}\n", style="bold green")
        npc_text.append(npc.description, style="white")
        
        npc_text.append(f"\n\n🧠 Personality:\n", style="bold cyan")
        npc_text.append(npc.personality, style="cyan")
        
        npc_text.append(f"\n\n📚 Background:\n", style="bold blue")
        npc_text.append(npc.background, style="blue")
        
        npc_text.append(f"\n\n😊 Current Mood:\n", style="bold yellow")
        npc_text.append(npc.current_mood, style="yellow")
        
        if npc.goals:
            npc_text.append(f"\n\n🎯 Goals:\n", style="bold green")
            npc_text.append(", ".join(npc.goals), style="green")
        
        if npc.fears:
            npc_text.append(f"\n\n😰 Fears:\n", style="bold red")
            npc_text.append(", ".join(npc.fears), style="red")
        
        # Relationship indicator
        relationship = npc.relationship_with_player
        if relationship > 0.3:
            rel_text = "Friendly"
            rel_style = "green"
        elif relationship < -0.3:
            rel_text = "Hostile"
            rel_style = "red"
        else:
            rel_text = "Neutral"
            rel_style = "yellow"
        
        npc_text.append(f"\n\n💝 Relationship: ", style="bold")
        npc_text.append(rel_text, style=rel_style)
        
        npc_panel = Panel(npc_text, title="NPC Encounter", border_style="green")
        self.console.print(npc_panel)
    
    def display_conversation_history(self, turn):
        """Display conversation history."""
        if not turn.conversation:
            return
        
        self.console.print("\n[bold cyan]💬 Conversation History:[/bold cyan]")
        
        for msg in turn.conversation:
            if msg.speaker == "player":
                self.console.print(f"[bold blue]You:[/bold blue] {msg.content}")
            else:
                self.console.print(f"[bold green]{turn.npc.name}:[/bold green] {msg.content}")
    
    def display_turn_outcome(self, turn_response):
        """Display the outcome of a turn."""
        outcome = turn_response.outcome
        
        # Color based on outcome
        if outcome.value == "success":
            color = "green"
            emoji = "✅"
        elif outcome.value == "failure":
            color = "red"
            emoji = "❌"
        else:
            color = "yellow"
            emoji = "🔄"
        
        outcome_text = Text()
        outcome_text.append(f"{emoji} {outcome.value.upper()}!\n", style=f"bold {color}")
        outcome_text.append(turn_response.outcome_description, style="white")
        
        if turn_response.consequences:
            outcome_text.append(f"\n\n📋 Consequences:\n", style="bold")
            for consequence in turn_response.consequences:
                outcome_text.append(f"• {consequence}\n", style="white")
        
        if turn_response.npc_reaction:
            outcome_text.append(f"\n\n😊 NPC Reaction:\n", style="bold")
            outcome_text.append(turn_response.npc_reaction, style="white")
        
        if turn_response.next_scenario_hint:
            outcome_text.append(f"\n\n🔮 What's Next:\n", style="bold")
            outcome_text.append(turn_response.next_scenario_hint, style="white")
        
        outcome_panel = Panel(outcome_text, title="Turn Outcome", border_style=color)
        self.console.print(outcome_panel)
    
    def display_game_statistics(self, game_state: GameState):
        """Display game statistics."""
        stats_table = Table(show_header=True, header_style="bold cyan")
        stats_table.add_column("Statistic", style="cyan")
        stats_table.add_column("Value", style="white")
        
        stats_table.add_row("Current Turn", str(game_state.current_turn))
        stats_table.add_row("Max Turns", str(game_state.max_turns))
        stats_table.add_row("Persuasion Successes", str(game_state.persuasion_successes))
        stats_table.add_row("Persuasion Failures", str(game_state.persuasion_failures))
        stats_table.add_row("Alternative Outcomes", str(game_state.alternative_outcomes))
        stats_table.add_row("Game Status", game_state.game_status)
        
        self.console.print("\n[bold cyan]📊 Game Statistics:[/bold cyan]")
        self.console.print(stats_table)
    
    def display_ending(self, ending_type, ending_description, reasons):
        """Display the game ending."""
        ending_text = Text()
        ending_text.append(f"🏁 GAME ENDING: {ending_type.value.upper()}\n\n", style="bold magenta")
        ending_text.append(ending_description, style="white")
        
        if reasons:
            ending_text.append(f"\n\n🎯 Ending Conditions Met:\n", style="bold")
            for reason in reasons:
                ending_text.append(f"• {reason}\n", style="white")
        
        ending_panel = Panel(ending_text, title="Game Complete", border_style="magenta")
        self.console.print(ending_panel)
    
    async def start_new_game(self):
        """Start a new game."""
        try:
            # Get world setting from player
            world_setting = Prompt.ask(
                "\n[bold cyan]Enter your world setting[/bold cyan]",
                default="A mysterious fantasy realm"
            )
            
            # Get player name (optional)
            player_name = Prompt.ask(
                "[bold cyan]Enter your character name (optional)[/bold cyan]",
                default=""
            )
            
            if not player_name:
                player_name = None
            
            # Show loading
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=self.console
            ) as progress:
                task = progress.add_task("Generating your world...", total=None)
                
                # Create new game
                self.current_game = await game_engine.create_new_game(world_setting, player_name)
                
                progress.update(task, description="World generated!")
            
            # Display world setup
            self.display_world_setup(self.current_game)
            
            # Start game loop
            await self.game_loop()
            
        except Exception as e:
            self.console.print(f"[bold red]Error starting game: {e}[/bold red]")
            logger.error(f"Error starting new game: {e}")
    
    async def game_loop(self):
        """Main game loop."""
        while self.current_game and self.current_game.game_status == "active":
            try:
                # Get current turn
                current_turn = None
                for turn in reversed(self.current_game.turns):
                    if turn.status in [TurnStatus.PENDING, TurnStatus.IN_PROGRESS]:
                        current_turn = turn
                        break
                
                if not current_turn:
                    break
                
                # Display scenario and NPC
                self.display_scenario(current_turn)
                self.display_npc(current_turn.npc)
                
                # Display conversation history if any
                if current_turn.conversation:
                    self.display_conversation_history(current_turn)
                
                # Get player input
                player_message = Prompt.ask(
                    f"\n[bold blue]What do you say to {current_turn.npc.name}?[/bold blue]"
                )
                
                if player_message.lower() in ['quit', 'exit', 'q']:
                    if Confirm.ask("Are you sure you want to quit?"):
                        break
                    continue
                
                # Process turn
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=self.console
                ) as progress:
                    task = progress.add_task("Processing your response...", total=None)
                    
                    turn_response = await game_engine.process_turn(
                        self.current_game.game_id, 
                        player_message
                    )
                    
                    progress.update(task, description="Response generated!")
                
                # Display outcome
                self.display_turn_outcome(turn_response)
                
                # Check if game should continue
                if not turn_response.game_continues or self.current_game.current_turn >= self.current_game.max_turns:
                    break
                
                # Show statistics
                if Confirm.ask("\n[bold cyan]Show game statistics?[/bold cyan]", default=False):
                    self.display_game_statistics(self.current_game)
                
                # Continue prompt
                if not Confirm.ask("\n[bold cyan]Continue to next turn?[/bold cyan]", default=True):
                    break
                
            except KeyboardInterrupt:
                if Confirm.ask("\n[bold red]Game interrupted. Quit?[/bold red]"):
                    break
            except Exception as e:
                self.console.print(f"[bold red]Error in game loop: {e}[/bold red]")
                logger.error(f"Error in game loop: {e}")
                break
        
        # Game ended
        if self.current_game:
            await self.end_game()
    
    async def end_game(self):
        """End the current game."""
        if not self.current_game:
            return
        
        # Determine ending
        ending_type, ending_description, reasons = ending_system.determine_ending(self.current_game)
        
        # Update game state
        game_engine.end_game(self.current_game.game_id, ending_type.value)
        
        # Display ending
        self.display_ending(ending_type, ending_description, reasons)
        
        # Show final statistics
        self.display_game_statistics(self.current_game)
        
        # Ask if player wants to play again
        if Confirm.ask("\n[bold cyan]Would you like to start a new game?[/bold cyan]", default=False):
            await self.start_new_game()


@app.command()
def main():
    """Run the Free-Chat RPG console application."""
    try:
        # Validate configuration
        validate_config()
        
        # Create and run game interface
        game_interface = GameInterface()
        game_interface.display_welcome()
        
        # Run the game
        asyncio.run(game_interface.start_new_game())
        
    except Exception as e:
        console.print(f"[bold red]Fatal error: {e}[/bold red]")
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
