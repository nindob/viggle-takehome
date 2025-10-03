# Free-Chat RPG with Dynamic World Setting

A text-based persuasion RPG where players engage in free-form conversations with NPCs to influence story outcomes. Built with Python backend and React frontend, powered by Google's Gemini API.

## Features

- **Dynamic World Generation**: AI-generated worlds, NPCs, and scenarios
- **Persuasion-Based Gameplay**: Free-form chat with branching outcomes
- **Adaptive Memory System**: Context-aware conversation history
- **Multiple Interfaces**: Console and modern web UI
- **Branching Endings**: Multiple story paths based on persuasion success
- **NPC Adaptation**: NPCs learn and adapt to player interactions

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- Gemini API key

### Installation

1. Clone the repository:
```bash
git clone <repo-url>
cd viggle_takehome_2.0
```

2. Set up Python environment:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your Gemini API key
```

4. Run console version:
```bash
python src/main.py
```

5. Run web version:
```bash
# Terminal 1: Start backend
python src/web/app.py

# Terminal 2: Start frontend
cd webui
npm install
npm run dev
```

## Example Playthrough

See [EXAMPLE_PLAYTHROUGH.md](EXAMPLE_PLAYTHROUGH.md) for a complete, detailed example of a full game session.

### Quick Example

```
Welcome to the Free-Chat RPG!
Enter your world setting: A cyberpunk city where corporations control everything

🌆 NEO-TOKYO 2087 - CORPORATE DOMINION 🌆

You find yourself in Neo-Tokyo 2087, where towering megacorporations cast long 
shadows over the neon-lit streets. The city pulses with digital energy, but 
beneath the glittering surface lies a web of corporate control, surveillance, 
and resistance.

Current Scenario: The Infiltration
You're standing outside the imposing CyberCorp Tower, the most powerful 
corporation in Neo-Tokyo. Your mission: infiltrate the building to retrieve 
sensitive data that could expose corporate corruption.

Current Dilemma: Sarah Chen, a security guard with a troubled past, is 
blocking your path to the main entrance. She looks nervous and suspicious 
of your presence.

Stakes: Success means gaining access to the building and a potential ally. 
Failure means being reported to corporate security.

> You: Hi there! I'm new to the area and got lost. Could you help me find the 
> nearest subway station?

Sarah Chen: *eyes you warily* "The subway? That's... unusual. Most people 
around here know where it is. What's your business in this district?"

🎯 ALTERNATIVE OUTCOME!
Sarah has revealed that she's suspicious but not immediately hostile. She's 
testing you to see if you're telling the truth.

Consequences:
• Sarah is more cautious but hasn't called security
• She's revealed that she's observant and knowledgeable about the area
• New opportunity to build trust through honesty

NPC Reaction: Thoughtful and guarded - she's sizing you up

[Continue to next turn...]
```

## Architecture

### Backend (Python)
- **Core Engine**: Game loop, turn management, outcome resolution
- **Memory System**: Adaptive context packing, episodic memory
- **LLM Integration**: Gemini API with structured prompts
- **Web API**: FastAPI with session management

### Frontend (React + TypeScript)
- **Modern UI**: Clean, responsive interface
- **Real-time Updates**: WebSocket integration for live gameplay
- **State Management**: React hooks for game state
- **Component Architecture**: Modular, reusable components

## Design Notes

### Core Loop
1. **World Setup**: Player defines setting, AI generates initial scenario
2. **Turn Structure**: Problem → Conversation → Outcome → Branch
3. **Memory Management**: Adaptive context packing under token limits
4. **Outcome Resolution**: Success/Failure/Alternative with branching

### LLM Integration
- Structured prompts for consistent output
- JSON schema validation for responses
- Context-aware conversation history
- Adaptive resistance based on past interactions

### Advanced Features
- **Adaptive Resistance**: NPCs learn and adapt to player persuasion attempts
- **Branching Endings**: Multiple story conclusions based on player choices
- **Journal System**: Comprehensive game history and insights
- **Memory Management**: Intelligent context packing for long conversations
- **Relationship Tracking**: Dynamic NPC relationship changes over time

### Extensibility
- Plugin system for new world types
- Customizable persuasion mechanics
- Moddable NPC personalities
- Export/import save games
- Custom ending conditions

## API Reference

### Console Interface
```python
from src.main import Game
game = Game()
game.start()
```

### Web API
```typescript
// Start new game
POST /api/game/start
{ "world_setting": "cyberpunk city" }

// Make conversation turn
POST /api/game/turn
{ "message": "Hello there!" }

// Get game state
GET /api/game/state
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details
