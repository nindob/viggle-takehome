/**
 * API client for the Free-Chat RPG backend.
 */

import axios, { AxiosResponse } from 'axios';

const API_BASE_URL = '/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Types
export interface World {
  name: string;
  description: string;
  atmosphere: string;
  key_locations: string[];
  factions: string[];
  current_location: string;
}

export interface NPC {
  name: string;
  description: string;
  personality: string;
  background: string;
  current_mood: string;
  resistance_level: number;
  relationship_with_player: number;
  secrets_known: string[];
  goals: string[];
  fears: string[];
}

export interface Scenario {
  title: string;
  description: string;
  current_dilemma: string;
  stakes: string;
  time_pressure?: string;
  environmental_factors: string[];
}

export interface ConversationMessage {
  speaker: string;
  content: string;
  timestamp: string;
  emotional_tone?: string;
}

export interface GameStartRequest {
  world_setting: string;
  player_name?: string;
}

export interface GameStartResponse {
  game_id: string;
  session_id: string;
  world: World;
  initial_scenario: Scenario;
  starting_npc: NPC;
  game_hook: string;
  message: string;
}

export interface TurnRequest {
  player_message: string;
}

export interface TurnResponse {
  npc_response: string;
  outcome: 'success' | 'failure' | 'alternative';
  outcome_description: string;
  consequences: string[];
  npc_reaction: string;
  next_scenario_hint?: string;
  updated_npc: NPC;
  game_continues: boolean;
  turn_number: number;
}

export interface GameStateResponse {
  game_id: string;
  world: World;
  current_turn: number;
  max_turns: number;
  game_status: string;
  current_scenario?: Scenario;
  current_npc?: NPC;
  conversation_history: ConversationMessage[];
  persuasion_successes: number;
  persuasion_failures: number;
  alternative_outcomes: number;
  game_log: string[];
  created_at: string;
  last_updated: string;
}

export interface GameStatistics {
  game_id: string;
  current_turn: number;
  max_turns: number;
  persuasion_successes: number;
  persuasion_failures: number;
  alternative_outcomes: number;
  total_turns: number;
  game_status: string;
  ending_type?: string;
  created_at: string;
  last_updated: string;
}

export interface EndingResponse {
  ending_type: string;
  ending_description: string;
  reasons: string[];
  final_statistics: GameStatistics;
}

export interface ErrorResponse {
  error: string;
  message: string;
  details?: Record<string, any>;
}

// API functions
export const gameApi = {
  // Start a new game
  startGame: async (request: GameStartRequest): Promise<GameStartResponse> => {
    const response: AxiosResponse<GameStartResponse> = await api.post('/game/start', request);
    return response.data;
  },

  // Process a turn
  processTurn: async (sessionId: string, request: TurnRequest): Promise<TurnResponse> => {
    const response: AxiosResponse<TurnResponse> = await api.post(`/game/${sessionId}/turn`, request);
    return response.data;
  },

  // Get game state
  getGameState: async (sessionId: string): Promise<GameStateResponse> => {
    const response: AxiosResponse<GameStateResponse> = await api.get(`/game/${sessionId}/state`);
    return response.data;
  },

  // Get game statistics
  getGameStatistics: async (sessionId: string): Promise<GameStatistics> => {
    const response: AxiosResponse<GameStatistics> = await api.get(`/game/${sessionId}/statistics`);
    return response.data;
  },

  // End game
  endGame: async (sessionId: string): Promise<EndingResponse> => {
    const response: AxiosResponse<EndingResponse> = await api.post(`/game/${sessionId}/end`);
    return response.data;
  },

  // Delete game session
  deleteGame: async (sessionId: string): Promise<void> => {
    await api.delete(`/game/${sessionId}`);
  },

  // Health check
  healthCheck: async (): Promise<{ status: string; timestamp: string; version: string; active_games: number; uptime: number }> => {
    const response = await api.get('/health');
    return response.data;
  },
};

// Error handling
export const handleApiError = (error: any): string => {
  if (error.response?.data?.message) {
    return error.response.data.message;
  }
  if (error.response?.data?.error) {
    return error.response.data.error;
  }
  if (error.message) {
    return error.message;
  }
  return 'An unexpected error occurred';
};

export default api;
