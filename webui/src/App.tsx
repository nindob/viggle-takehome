import React, { useState, useEffect } from 'react';
import { GameProvider } from './contexts/GameContext';
import { Header } from './components/Header';
import { GameSetup } from './components/GameSetup';
import { GameInterface } from './components/GameInterface';
import { GameEnding } from './components/GameEnding';
import { LoadingSpinner } from './components/LoadingSpinner';
import { ErrorBoundary } from './components/ErrorBoundary';
import { gameApi, handleApiError } from './api';
import { GameStateResponse, EndingResponse } from './api';

type GamePhase = 'setup' | 'playing' | 'ending' | 'loading' | 'error';

function App() {
  const [gamePhase, setGamePhase] = useState<GamePhase>('setup');
  const [gameState, setGameState] = useState<GameStateResponse | null>(null);
  const [ending, setEnding] = useState<EndingResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [hasExistingSession, setHasExistingSession] = useState(false);

  // Check for existing session on mount
  useEffect(() => {
    const savedSessionId = localStorage.getItem('viggle-rpg-session');
    if (savedSessionId) {
      setSessionId(savedSessionId);
      setHasExistingSession(true);
      // Show setup with option to continue
      setGamePhase('setup');
    }
  }, []);

  const loadGameState = async (sessionId: string) => {
    try {
      setGamePhase('loading');
      setError(null);
      
      const state = await gameApi.getGameState(sessionId);
      setGameState(state);
      
      if (state.game_status === 'completed') {
        setGamePhase('ending');
      } else {
        setGamePhase('playing');
      }
    } catch (err) {
      console.error('Failed to load game state:', err);
      setError(handleApiError(err));
      setGamePhase('error');
      // Clear invalid session
      localStorage.removeItem('viggle-rpg-session');
      setSessionId(null);
    }
  };

  const startNewGame = async (worldSetting: string, playerName?: string) => {
    try {
      setGamePhase('loading');
      setError(null);

      const response = await gameApi.startGame({
        world_setting: worldSetting,
        player_name: playerName,
      });

      // Use the session ID returned from the backend
      const newSessionId = response.session_id;
      setSessionId(newSessionId);
      setHasExistingSession(false);
      localStorage.setItem('viggle-rpg-session', newSessionId);

      // Load the initial game state
      await loadGameState(newSessionId);
    } catch (err) {
      console.error('Failed to start new game:', err);
      setError(handleApiError(err));
      setGamePhase('error');
    }
  };

  const continueGame = async () => {
    if (!sessionId) return;

    try {
      setGamePhase('loading');
      setError(null);
      setHasExistingSession(false);

      // Load the existing game state
      await loadGameState(sessionId);
    } catch (err) {
      console.error('Failed to continue game:', err);
      setError(handleApiError(err));
      setGamePhase('error');
      // Clear invalid session
      localStorage.removeItem('viggle-rpg-session');
      setSessionId(null);
      setHasExistingSession(false);
    }
  };

  const processTurn = async (playerMessage: string) => {
    if (!sessionId) return;

    try {
      setGamePhase('loading');
      setError(null);

      await gameApi.processTurn(sessionId, {
        player_message: playerMessage,
      });

      // Reload game state to get updated conversation
      await loadGameState(sessionId);
    } catch (err) {
      console.error('Failed to process turn:', err);
      setError(handleApiError(err));
      setGamePhase('error');
    }
  };

  const endGame = async () => {
    if (!sessionId) return;
    
    try {
      setGamePhase('loading');
      setError(null);
      
      const endingResponse = await gameApi.endGame(sessionId);
      setEnding(endingResponse);
      setGamePhase('ending');
    } catch (err) {
      console.error('Failed to end game:', err);
      setError(handleApiError(err));
      setGamePhase('error');
    }
  };

  const resetGame = () => {
    setGameState(null);
    setEnding(null);
    setError(null);
    setSessionId(null);
    setHasExistingSession(false);
    setGamePhase('setup');
    localStorage.removeItem('viggle-rpg-session');
  };

  const retry = () => {
    setError(null);
    if (sessionId) {
      loadGameState(sessionId);
    } else {
      setGamePhase('setup');
    }
  };

  return (
    <ErrorBoundary>
      <div className="min-h-screen bg-gradient-to-br from-secondary-50 to-primary-50">
        <Header 
          gamePhase={gamePhase}
          onReset={resetGame}
          gameState={gameState}
        />
        
        <main className="container mx-auto px-4 py-8">
          {gamePhase === 'loading' && (
            <div className="flex justify-center items-center min-h-[400px]">
              <LoadingSpinner size="large" />
            </div>
          )}
          
          {gamePhase === 'error' && (
            <div className="max-w-2xl mx-auto">
              <div className="card border-danger-200 bg-danger-50">
                <div className="text-center">
                  <div className="text-danger-600 text-6xl mb-4">⚠️</div>
                  <h2 className="text-2xl font-bold text-danger-800 mb-2">
                    Something went wrong
                  </h2>
                  <p className="text-danger-700 mb-6">{error}</p>
                  <div className="space-x-4">
                    <button onClick={retry} className="btn btn-primary">
                      Try Again
                    </button>
                    <button onClick={resetGame} className="btn btn-secondary">
                      Start Over
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}
          
          {gamePhase === 'setup' && (
            <GameSetup
              onStartGame={startNewGame}
              onContinueGame={continueGame}
              hasExistingSession={hasExistingSession}
            />
          )}
          
          {gamePhase === 'playing' && gameState && (
            <GameProvider value={{ gameState, processTurn, endGame }}>
              <GameInterface />
            </GameProvider>
          )}
          
          {gamePhase === 'ending' && ending && (
            <GameEnding ending={ending} onNewGame={resetGame} />
          )}
        </main>
      </div>
    </ErrorBoundary>
  );
}

export default App;
