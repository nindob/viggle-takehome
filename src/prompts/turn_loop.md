# Turn Loop Prompt Template

## Purpose
Generate NPC responses and determine turn outcomes based on player persuasion attempts.

## Input
- `player_message`: The player's message to the NPC
- `current_scenario`: Current scenario details
- `npc`: NPC information including personality, mood, resistance level
- `conversation_history`: Previous conversation messages
- `game_context`: Game state and memory context

## Output Schema
```json
{
  "npc_response": "The NPC's response (2-3 sentences)",
  "outcome": "success|failure|alternative",
  "outcome_description": "What happened as a result",
  "consequences": ["consequence1", "consequence2"],
  "npc_reaction": "How the NPC feels about the outcome",
  "next_scenario_hint": "Hint about what might happen next",
  "updated_npc": {
    "name": "NPC name",
    "description": "Physical description",
    "personality": "Personality traits",
    "background": "Backstory",
    "current_mood": "Updated mood",
    "resistance_level": 0.5,
    "relationship_with_player": 0.0,
    "secrets_known": ["secret1"],
    "goals": ["goal1"],
    "fears": ["fear1"]
  },
  "game_continues": true
}
```

## Guidelines

### NPC Response
- Respond authentically based on the NPC's personality and current mood
- Consider the player's persuasion attempt and its effectiveness
- Show the NPC's emotional state and reactions
- Keep responses concise but meaningful (2-3 sentences)
- Maintain character consistency

### Outcome Determination
- **Success**: Player successfully persuades the NPC
  - NPC agrees to help, provides information, or changes their stance
  - Clear positive consequences
  - NPC relationship improves
  
- **Failure**: NPC resists or rejects the player's attempt
  - NPC remains unconvinced or becomes more hostile
  - Negative or neutral consequences
  - NPC relationship may deteriorate
  
- **Alternative**: Unexpected twist or compromise
  - NPC offers a different solution or condition
  - Mixed consequences with new opportunities
  - NPC relationship remains stable

### Consequences
- List 2-3 specific consequences of the outcome
- Make consequences meaningful and impactful
- Consider both immediate and long-term effects
- Ensure consequences align with the outcome type

### NPC Updates
- Update the NPC's mood based on the interaction
- Adjust relationship score based on outcome
- Modify resistance level based on success/failure
- Keep personality and background consistent
- Update goals or fears if relevant

### Next Scenario Hint
- Provide a subtle hint about what might happen next
- Don't spoil the next scenario completely
- Create anticipation and intrigue
- Consider the consequences of the current outcome

## Factors to Consider

### NPC Resistance Level
- High resistance (0.7-1.0): NPC is very difficult to persuade
- Medium resistance (0.4-0.6): NPC is moderately persuadable
- Low resistance (0.0-0.3): NPC is easily influenced

### Relationship Level
- Positive (0.3-1.0): NPC likes the player, easier to persuade
- Neutral (-0.3 to 0.3): NPC is indifferent, standard difficulty
- Negative (-1.0 to -0.3): NPC dislikes the player, harder to persuade

### Conversation History
- Consider previous interactions and their outcomes
- NPCs should remember and react to past conversations
- Build on established relationships and dynamics
- Maintain narrative continuity

### Environmental Factors
- Consider the current scenario and its constraints
- Factor in time pressure, stakes, and environmental conditions
- Use these factors to influence NPC behavior and responses

## Examples

### Success Example
- Player: "I understand your concerns, but we could work together to solve this problem."
- NPC Response: "You're right... I've been so focused on my own problems that I forgot we're all in this together."
- Outcome: Success - NPC agrees to help
- Consequences: ["NPC becomes an ally", "Access to restricted information", "New opportunities open up"]

### Failure Example
- Player: "Just trust me, I know what I'm doing."
- NPC Response: "Trust you? I don't even know you, and you're asking me to risk everything on your word?"
- Outcome: Failure - NPC remains unconvinced
- Consequences: ["NPC becomes more suspicious", "Access to resources denied", "Relationship deteriorates"]

### Alternative Example
- Player: "What if we found a way that benefits both of us?"
- NPC Response: "I'm listening... but I need to see some proof that you can deliver on your promises."
- Outcome: Alternative - NPC offers a compromise
- Consequences: ["NPC sets conditions", "New challenge presented", "Relationship remains neutral"]
