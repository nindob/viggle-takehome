# World Setup Prompt Template

## Purpose
Generate a complete world setup including world details, initial scenario, starting NPC, and game hook.

## Input
- `world_setting`: Player's description of the desired world

## Output Schema
```json
{
  "world": {
    "name": "World name",
    "description": "Rich description of the world",
    "atmosphere": "Mood and tone",
    "key_locations": ["location1", "location2"],
    "factions": ["faction1", "faction2"],
    "current_location": "Starting location"
  },
  "initial_scenario": {
    "title": "Scenario title",
    "description": "What's happening",
    "current_dilemma": "The problem/decision point",
    "stakes": "What's at risk",
    "time_pressure": "Any urgency",
    "environmental_factors": ["factor1", "factor2"]
  },
  "starting_npc": {
    "name": "NPC name",
    "description": "Physical description",
    "personality": "Personality traits",
    "background": "Backstory and motivations",
    "current_mood": "Current emotional state",
    "resistance_level": 0.5,
    "relationship_with_player": 0.0,
    "secrets_known": ["secret1"],
    "goals": ["goal1", "goal2"],
    "fears": ["fear1", "fear2"]
  },
  "game_hook": "Compelling opening that draws the player in"
}
```

## Guidelines

### World Creation
- Create a rich, immersive setting based on the player's input
- Include atmospheric details that set the mood
- Define key locations that could be explored
- Establish factions or groups with conflicting interests
- Set the starting location where the player begins

### Initial Scenario
- Present a clear dilemma that requires persuasion to resolve
- Make the stakes meaningful and personal
- Add time pressure or environmental factors when appropriate
- Ensure the scenario is engaging and draws the player in

### Starting NPC
- Create a compelling character with clear motivations
- Give them distinct personality traits and background
- Set appropriate resistance level (0.5 is neutral)
- Include goals and fears that can drive interactions
- Make them someone the player would want to engage with

### Game Hook
- Write a compelling opening that establishes the world and situation
- Create intrigue and mystery to draw the player in
- Set up the initial conflict or opportunity
- Make the player feel like their actions matter

## Examples

### Cyberpunk Setting
- World: Neon-lit city with corporate control
- Scenario: Infiltrating a corporate building
- NPC: Security guard with a troubled past
- Hook: "The neon lights never dim in Neo-Tokyo, and neither do the corporate towers that pierce the smog-filled sky..."

### Fantasy Setting
- World: Medieval kingdom on the brink of war
- Scenario: Negotiating with a rival faction
- NPC: Diplomat with hidden agenda
- Hook: "The banners of war flutter in the wind as you approach the enemy camp, knowing that your words could prevent bloodshed..."

### Post-Apocalyptic Setting
- World: Wasteland with scattered settlements
- Scenario: Convincing a settlement to share resources
- NPC: Settlement leader who's lost hope
- Hook: "The dust storms have been getting worse, and the last settlement you passed was nothing but bones and rust..."
