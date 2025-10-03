"""
LLM integration using Google's Gemini API.
"""

import json
import logging
from typing import Dict, Any, Optional, List
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from .config import get_settings
from .models import LLMRequest, LLMResponse, WorldSetupResponse, TurnResponse

logger = logging.getLogger(__name__)
settings = get_settings()


class GeminiClient:
    """Client for interacting with Google's Gemini API."""
    
    def __init__(self):
        """Initialize the Gemini client."""
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(
            model_name=settings.gemini_model,
            generation_config=genai.types.GenerationConfig(
                # Keep outputs concise for UI readability but allow enough for complete JSON
                temperature=min(max(settings.gemini_temperature, 0.2), 0.8),
                max_output_tokens=min(settings.gemini_max_tokens, 600),
                top_p=0.8,
                top_k=40,
            ),
            safety_settings={
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            }
        )
    
    async def generate_response(self, request: LLMRequest) -> LLMResponse:
        """Generate a response using the Gemini API with performance optimizations."""
        try:
            # Build the full prompt with context
            full_prompt = self._build_prompt(request.prompt, request.context)

            # Performance optimization: Log prompt token count for monitoring
            prompt_tokens = len(full_prompt.split())
            logger.info(f"Generating response with {prompt_tokens} prompt tokens")

            # Generate response with timing
            import time
            start_time = time.time()
            response = await self._generate_async(full_prompt)
            generation_time = time.time() - start_time

            completion_tokens = len(response.text.split())
            logger.info(f"Response generated in {generation_time:.2f}s with {completion_tokens} tokens")

            return LLMResponse(
                content=response.text,
                model=settings.gemini_model,
                usage={
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "generation_time": generation_time
                }
            )

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise
    
    def _build_prompt(self, prompt: str, context: Dict[str, Any]) -> str:
        """Build the full prompt with context."""
        context_str = ""
        if context:
            context_str = f"\n\nContext:\n{json.dumps(context, indent=2)}"
        
        return f"{prompt}{context_str}"
    
    async def _generate_async(self, prompt: str) -> Any:
        """Generate response asynchronously."""
        # Note: The current Gemini API doesn't have async support
        # This is a placeholder for future async implementation
        response = self.model.generate_content(prompt)

        # Check if response is valid
        if not response or not response.text:
            logger.warning("Empty response from Gemini API")
            raise ValueError("Empty response from Gemini API")

        return response

    def _repair_incomplete_json(self, content: str) -> str:
        """Attempt to repair incomplete JSON responses."""
        content = content.strip()

        # Handle the specific case from the error log: missing comma after resistance_level field
        if '"resistance_level": 0' in content and not content.endswith('}'):
            # Check if we need to add missing fields after resistance_level
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if '"resistance_level"' in line and i == len(lines) - 1:
                    # This is the last line and it's resistance_level, add missing fields
                    content += ',\n        "relationship_with_player": 0.0,\n        "secrets_known": ["Unknown secrets"],\n        "goals": ["Unknown goals"],\n        "fears": ["Unknown fears"]\n    },\n    "game_hook": "An adventure begins..."\n}'
                    break

        # Count braces to see if JSON is incomplete
        open_braces = content.count('{')
        close_braces = content.count('}')

        # If we have unclosed braces, try to close them
        if open_braces > close_braces:
            missing_braces = open_braces - close_braces
            content += '}' * missing_braces

        # Count brackets for arrays
        open_brackets = content.count('[')
        close_brackets = content.count(']')

        if open_brackets > close_brackets:
            missing_brackets = open_brackets - close_brackets
            content += ']' * missing_brackets

        # If the last field looks incomplete (ends with quote but no comma or brace)
        if content.endswith('"') and not content.endswith('",') and not content.endswith('"}'):
            # Try to find where the incomplete field started
            lines = content.split('\n')
            if lines:
                last_line = lines[-1].strip()
                if ':' in last_line and last_line.endswith('"'):
                    # This looks like an incomplete string field, let's close it properly
                    content = content.rstrip() + '"'
                    if not content.endswith('"}'):
                        content += '\n    }\n}'

        return content

    def _fix_gemini_data_types(self, data: Dict[str, Any]):
        """Fix Gemini's tendency to return lists instead of strings for certain fields."""

        # Fix NPC fields (both starting_npc and updated_npc)
        npc_keys = ["starting_npc", "updated_npc"]
        for npc_key in npc_keys:
            if npc_key in data:
                npc = data[npc_key]
                string_fields = ["personality", "background", "current_mood", "description"]
                for field in string_fields:
                    if field in npc and isinstance(npc[field], list):
                        # Join list items into a string
                        npc[field] = ", ".join(str(item) for item in npc[field])

        # Fix scenario fields (both initial_scenario and regular scenarios)
        scenario_keys = ["initial_scenario", "scenario"]
        for scenario_key in scenario_keys:
            if scenario_key in data:
                scenario = data[scenario_key]
                string_fields = ["title", "description", "current_dilemma", "stakes", "time_pressure"]
                for field in string_fields:
                    if field in scenario and isinstance(scenario[field], list):
                        scenario[field] = " ".join(str(item) for item in scenario[field])

        # Fix world fields
        if "world" in data:
            world = data["world"]
            string_fields = ["name", "description", "atmosphere", "current_location"]
            for field in string_fields:
                if field in world and isinstance(world[field], list):
                    world[field] = " ".join(str(item) for item in world[field])

        # Fix turn response fields
        turn_string_fields = ["npc_response", "outcome_description", "npc_reaction", "next_scenario_hint"]
        for field in turn_string_fields:
            if field in data and isinstance(data[field], list):
                data[field] = " ".join(str(item) for item in data[field])

    async def generate_world_setup(self, world_setting: str) -> WorldSetupResponse:
        """Generate initial world setup."""
        prompt = f"""You are a master game designer using Gemini to create an immersive persuasion-based RPG world.

The player has requested this world setting: "{world_setting}"

Your task is to create a COMPLETELY ORIGINAL world, scenario, and character that perfectly fits this setting. Think deeply about what kind of conflicts, characters, and situations would naturally arise in this world.

For the world: Create unique locations, factions, and atmosphere that match the setting
For the NPC: Create a character whose name, appearance, background, and motivations fit perfectly in this world
For the scenario: Create a realistic situation with proper context - don't just jump into conflict. Set the scene like a D&D game master would.

The initial scenario should:
1. Give context about where the player is and what's happening around them
2. Introduce the NPC naturally within the setting
3. Build up to the dilemma with proper background/motivation
4. Present a specific choice that requires persuasion to resolve

EXAMPLE OF GOOD FLOW:
- Setting context: "You find yourself in the neon-lit undercity of Neo-Tokyo..."
- NPC introduction: "A cybernetic broker named Kex approaches you..."
- Background buildup: "She explains that corporate security is closing in..."
- Specific dilemma: "She offers to sell you illegal data that could save your friend but wants you to frame an innocent person - do you agree to her terms, try to negotiate a different deal, or refuse and find another way?"

You MUST respond with valid JSON only, no additional text.

{{
    "world": {{
        "name": "A unique world name that fits the {world_setting} setting",
        "description": "2-3 sentences describing this specific world that matches the setting perfectly",
        "atmosphere": "Brief mood description (max 10 words)",
        "key_locations": ["setting-appropriate location1", "setting-appropriate location2", "setting-appropriate location3"],
        "factions": ["faction that makes sense for {world_setting}", "opposing faction", "neutral group"],
        "current_location": "Specific starting location that fits the setting"
    }},
    "initial_scenario": {{
        "title": "Brief scenario title (max 5 words)",
        "description": "Clear context in 2-3 sentences: where you are and what's happening. Keep under 50 words but be descriptive.",
        "current_dilemma": "A direct question presenting a clear choice. Keep under 40 words: 'Do you [option A], [option B], or [option C]?' Be specific about the choices.",
        "stakes": "Clear consequences in 1-2 sentences (max 30 words)",
        "time_pressure": "Brief reason for urgency (max 20 words)",
        "environmental_factors": ["factor1", "factor2"]
    }},
    "starting_npc": {{
        "name": "A name that fits perfectly in the {world_setting} world",
        "description": "Clear physical description in 1-2 sentences (max 30 words)",
        "personality": "4-5 key traits, comma-separated (max 25 words total)",
        "background": "Background explaining their motivation in 1-2 sentences (max 30 words)",
        "current_mood": "Single word or short phrase mood",
        "resistance_level": 0.5,
        "relationship_with_player": 0.0,
        "secrets_known": ["setting-relevant secret"],
        "goals": ["main goal", "personal motivation"],
        "fears": ["primary fear", "secondary concern"]
    }},
    "game_hook": "2-3 sentences maximum that set the scene and introduce the situation. Be concise but engaging."
}}"""
        
        request = LLMRequest(prompt=prompt, context={"world_setting": world_setting})
        response = await self.generate_response(request)

        try:
            # Clean up the response content - remove markdown code blocks if present
            content = response.content.strip()
            if content.startswith('```json'):
                content = content[7:]  # Remove ```json
            if content.endswith('```'):
                content = content[:-3]  # Remove ```
            content = content.strip()

            # Try to parse JSON, if it fails try to repair it
            try:
                data = json.loads(content)
            except json.JSONDecodeError:
                logger.warning("Initial JSON parse failed, attempting repair...")
                repaired_content = self._repair_incomplete_json(content)
                data = json.loads(repaired_content)

            # Fix Gemini's tendency to return lists instead of strings
            self._fix_gemini_data_types(data)

            # Ensure game_hook field is present
            if 'game_hook' not in data:
                data['game_hook'] = "An adventure begins in this fascinating world..."

            return WorldSetupResponse(**data)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse world setup response: {e}")
            logger.error(f"Raw response content: {response.content}")
            # Fallback to a default world setup
            return self._create_fallback_world_setup(world_setting)
    
    async def generate_turn_response(
        self,
        player_message: str,
        current_scenario: Dict[str, Any],
        npc: Dict[str, Any],
        conversation_history: List[Dict[str, str]],
        game_context: Dict[str, Any]
    ) -> TurnResponse:
        """Generate NPC response and determine turn outcome."""
        prompt = f"""You are an expert RPG game master using Gemini to run a persuasion-based encounter.

Current Scenario: {json.dumps(current_scenario, indent=2)}
NPC: {json.dumps(npc, indent=2)}
Player's message: "{player_message}"

Conversation History:
{json.dumps(conversation_history, indent=2)}

Game Context: {json.dumps(game_context, indent=2)}

Generate the NPC's response and determine the outcome. The NPC should:
1. Respond authentically based on their personality and current mood
2. Consider the player's persuasion attempt carefully
3. React based on their resistance level and relationship with the player
4. Provide EXACTLY 3-4 sentences in their response
5. Provide a clear outcome (success, failure, or alternative)

IMPORTANT: Respond with valid JSON only, no additional text.

{{
    "npc_response": "The NPC's response (EXACTLY 3-4 sentences)",
    "outcome": "success|failure|alternative",
    "outcome_description": "What happened as a result",
    "consequences": ["consequence1", "consequence2"],
    "npc_reaction": "How the NPC feels about the outcome",
    "next_scenario_hint": "Hint about what might happen next",
    "updated_npc": {{
        "name": "{npc.get('name', 'Unknown')}",
        "description": "{npc.get('description', '')}",
        "personality": "{npc.get('personality', '')}",
        "background": "{npc.get('background', '')}",
        "current_mood": "Updated mood based on interaction",
        "resistance_level": {npc.get('resistance_level', 0.5)},
        "relationship_with_player": {npc.get('relationship_with_player', 0.0)},
        "secrets_known": {json.dumps(npc.get('secrets_known', []))},
        "goals": {json.dumps(npc.get('goals', []))},
        "fears": {json.dumps(npc.get('fears', []))}
    }},
    "game_continues": true
}}"""
        
        request = LLMRequest(prompt=prompt, context={
            "player_message": player_message,
            "current_scenario": current_scenario,
            "npc": npc,
            "conversation_history": conversation_history,
            "game_context": game_context
        })
        
        response = await self.generate_response(request)
        
        try:
            # Clean up the response content - remove markdown code blocks if present
            content = response.content.strip()
            if content.startswith('```json'):
                content = content[7:]  # Remove ```json
            if content.endswith('```'):
                content = content[:-3]  # Remove ```
            content = content.strip()

            # Try to parse JSON, if it fails try to repair it
            try:
                data = json.loads(content)
            except json.JSONDecodeError:
                logger.warning("Initial JSON parse failed, attempting repair...")
                repaired_content = self._repair_incomplete_json(content)
                data = json.loads(repaired_content)

            # Fix Gemini's data types
            self._fix_gemini_data_types(data)

            return TurnResponse(**data)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse turn response: {e}")
            logger.error(f"Raw response content: {response.content}")
            # Fallback response
            return self._create_fallback_turn_response(player_message, npc)
    
    async def generate_next_scenario(
        self,
        previous_outcome: str,
        world: Dict[str, Any],
        npc: Dict[str, Any],
        game_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate the next scenario based on previous outcomes."""
        prompt = f"""You are a master game designer using Gemini to create the next scenario in a persuasion-based RPG.

Previous Outcome: {previous_outcome}
World Setting: {json.dumps(world, indent=2)}
Current NPC: {json.dumps(npc, indent=2)}
Game Context: {json.dumps(game_context, indent=2)}

Create a new scenario that:
1. Naturally flows from the previous outcome and maintains the world's authenticity
2. Provides D&D-style context before jumping to conflict - describe the environment, what's changed since last turn, how the NPC is reacting
3. The scenario should feel organic to the world setting - if it's cyberpunk, involve corporate intrigue; if medieval fantasy, involve political conflicts, etc.
4. Build up tension gradually before presenting the choice
5. The dilemma should be a natural consequence of the previous outcome and require meaningful persuasion

STRUCTURE YOUR SCENARIO LIKE THIS:
- Environmental context: What's happening around you now, changes since last turn
- NPC reaction: How they're responding to the previous outcome
- Rising tension: New developments or complications
- Specific dilemma: A choice that makes sense in this world and requires persuasion

IMPORTANT: Make this feel like a real continuation of the story, not a random new problem. Respond with valid JSON only.

{{
    "title": "Brief title (max 5 words)",
    "description": "CONCISE context in 2-3 sentences: what changed since last turn, NPC's reaction, and current situation. Be direct and engaging.",
    "current_dilemma": "A SINGLE direct question under 25 words: 'Do you [option A], [option B], or [option C]?' Make it flow from the previous outcome.",
    "stakes": "ONE sentence about consequences (max 15 words)",
    "time_pressure": "Brief urgency reason (max 10 words)",
    "environmental_factors": ["factor1", "factor2"]
}}"""
        
        request = LLMRequest(prompt=prompt, context={
            "previous_outcome": previous_outcome,
            "world": world,
            "npc": npc,
            "game_context": game_context
        })
        
        response = await self.generate_response(request)
        
        try:
            # Clean up the response content - remove markdown code blocks if present
            content = response.content.strip()
            if content.startswith('```json'):
                content = content[7:]  # Remove ```json
            if content.endswith('```'):
                content = content[:-3]  # Remove ```
            content = content.strip()

            # Try to parse JSON, if it fails try to repair it
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                logger.warning("Initial JSON parse failed, attempting repair...")
                repaired_content = self._repair_incomplete_json(content)
                return json.loads(repaired_content)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse next scenario: {e}")
            logger.error(f"Raw response content: {response.content}")
            return self._create_fallback_scenario()
    
    def _create_fallback_world_setup(self, world_setting: str) -> WorldSetupResponse:
        """Create a fallback world setup if JSON parsing fails."""
        from .models import World, Scenario, NPC

        # Create more contextual fallback based on setting
        if "cyberpunk" in world_setting.lower() or "cyber" in world_setting.lower():
            world_name = "Neo-Metropolis"
            npc_name = "Zara Chen"
            description = "A corporate data analyst with cybernetic implants"
            location = "Data Hub Terminal"
            dilemma = "Zara offers you illegal corporate data that could expose corruption, but accepting means becoming a target of powerful corporations - do you take the data and risk everything, try to negotiate protection first, or walk away?"
        elif "medieval" in world_setting.lower() or "fantasy" in world_setting.lower():
            world_name = "The Realm of Aethros"
            npc_name = "Sir Gareth"
            description = "A battle-worn knight with a tarnished reputation"
            location = "The King's Tavern"
            dilemma = "Sir Gareth asks you to vouch for his honor before the court tomorrow, knowing he was falsely accused but has no proof - do you risk your own reputation to defend him, demand evidence first, or refuse to get involved?"
        elif "space" in world_setting.lower() or "sci-fi" in world_setting.lower():
            world_name = "Epsilon Station"
            npc_name = "Commander Nova"
            description = "A veteran space captain with a haunted expression"
            location = "Station Command Center"
            dilemma = "Commander Nova reveals that the station's life support will fail in hours unless someone volunteers for a dangerous repair mission - do you volunteer yourself, try to convince her to find another solution, or suggest sending someone else?"
        else:
            world_name = f"The {world_setting} Realm"
            npc_name = "Morgan"
            description = "A weathered individual with secrets in their eyes"
            location = "Central Meeting Point"
            dilemma = f"Morgan reveals a crisis is brewing in the {world_setting} and needs your help to prevent disaster, but their plan involves significant personal risk - do you agree to help immediately, demand more details about the risks, or try to find a safer alternative?"

        return WorldSetupResponse(
            world=World(
                name=world_name,
                description=f"A richly detailed world immersed in the essence of {world_setting}, where every location and character feels authentic to the setting",
                atmosphere="Tense with underlying currents of conflict and opportunity",
                key_locations=[location, "Safe Haven", "Danger Zone"],
                factions=["The Establishment", "The Resistance", "Neutral Traders"],
                current_location=location
            ),
            initial_scenario=Scenario(
                title="A Critical Moment",
                description=f"You find yourself in {location}, where the atmosphere is thick with tension. Recent events have left everyone on edge, and you can sense that important decisions are being made. The air crackles with the energy of impending change.",
                current_dilemma=dilemma,
                stakes="The fate of many hangs in the balance, and your choice will have far-reaching consequences",
                time_pressure="Time is running out",
                environmental_factors=["High tension", "Time pressure", "Hidden agendas"]
            ),
            starting_npc=NPC(
                name=npc_name,
                description=description,
                personality="Determined but cautious, carrying the weight of responsibility",
                background=f"Someone who has seen the darker side of {world_setting} and is trying to make things right",
                current_mood="Urgently concerned",
                resistance_level=0.5,
                relationship_with_player=0.0,
                secrets_known=["The true nature of the crisis"],
                goals=["Prevent disaster", "Protect innocent people"],
                fears=["Failure", "Making the wrong choice", "Time running out"]
            ),
            game_hook=f"In the heart of {world_name}, a pivotal moment has arrived. The decisions made in the next few minutes will shape the future of this world, and you find yourself at the center of it all..."
        )
    
    def _create_fallback_turn_response(self, player_message: str, npc: Dict[str, Any]) -> TurnResponse:
        """Create a fallback turn response if JSON parsing fails."""
        from .models import NPC, OutcomeType
        
        return TurnResponse(
            npc_response="The NPC considers your words carefully, their expression unreadable.",
            outcome=OutcomeType.ALTERNATIVE,
            outcome_description="The situation remains unresolved, but new possibilities emerge.",
            consequences=["The NPC is more cautious", "New information is revealed"],
            npc_reaction="Thoughtful and guarded",
            updated_npc=NPC(**npc),
            game_continues=True
        )
    
    def _create_fallback_scenario(self) -> Dict[str, Any]:
        """Create a fallback scenario if JSON parsing fails."""
        return {
            "title": "Unexpected Development",
            "description": "The situation takes an unexpected turn",
            "current_dilemma": "The situation has escalated and you must choose: do you take immediate action to resolve this crisis, seek help from an ally, or try to negotiate a peaceful solution?",
            "stakes": "Your reputation and future opportunities",
            "time_pressure": "Time is running out",
            "environmental_factors": ["Pressure", "Uncertainty"]
        }


# Global client instance
gemini_client = GeminiClient()
