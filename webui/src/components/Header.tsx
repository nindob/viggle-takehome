import React from 'react';
import { Gamepad2, RotateCcw, BarChart3 } from 'lucide-react';
import { GameStateResponse } from '../api';

interface HeaderProps {
  gamePhase: string;
  onReset: () => void;
  gameState: GameStateResponse | null;
}

export const Header: React.FC<HeaderProps> = ({ gamePhase, onReset, gameState }) => {
  const showStats = gamePhase === 'playing' && gameState;
  
  return (
    <header className="bg-white shadow-sm border-b border-secondary-200">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-primary-100 rounded-lg">
              <Gamepad2 className="h-6 w-6 text-primary-600" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gradient">
                Free-Chat RPG
              </h1>
              <p className="text-sm text-secondary-600">
                Dynamic World Setting
              </p>
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            {showStats && (
              <div className="hidden md:flex items-center space-x-6 text-sm">
                <div className="flex items-center space-x-2">
                  <BarChart3 className="h-4 w-4 text-secondary-500" />
                  <span className="text-secondary-600">
                    Turn {gameState.current_turn}/{gameState.max_turns}
                  </span>
                </div>
                <div className="flex items-center space-x-4">
                  <div className="flex items-center space-x-1">
                    <div className="w-2 h-2 bg-success-500 rounded-full"></div>
                    <span className="text-secondary-600">
                      {gameState.persuasion_successes} Successes
                    </span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <div className="w-2 h-2 bg-danger-500 rounded-full"></div>
                    <span className="text-secondary-600">
                      {gameState.persuasion_failures} Failures
                    </span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <div className="w-2 h-2 bg-warning-500 rounded-full"></div>
                    <span className="text-secondary-600">
                      {gameState.alternative_outcomes} Alternatives
                    </span>
                  </div>
                </div>
              </div>
            )}
            
            {gamePhase !== 'setup' && (
              <button
                onClick={onReset}
                className="btn btn-secondary flex items-center space-x-2"
                title="Start a new game"
              >
                <RotateCcw className="h-4 w-4" />
                <span className="hidden sm:inline">New Game</span>
              </button>
            )}
          </div>
        </div>
        
        {showStats && (
          <div className="md:hidden mt-4 pt-4 border-t border-secondary-200">
            <div className="flex items-center justify-between text-sm">
              <div className="flex items-center space-x-2">
                <BarChart3 className="h-4 w-4 text-secondary-500" />
                <span className="text-secondary-600">
                  Turn {gameState.current_turn}/{gameState.max_turns}
                </span>
              </div>
              <div className="flex items-center space-x-4">
                <div className="flex items-center space-x-1">
                  <div className="w-2 h-2 bg-success-500 rounded-full"></div>
                  <span className="text-secondary-600">
                    {gameState.persuasion_successes}
                  </span>
                </div>
                <div className="flex items-center space-x-1">
                  <div className="w-2 h-2 bg-danger-500 rounded-full"></div>
                  <span className="text-secondary-600">
                    {gameState.persuasion_failures}
                  </span>
                </div>
                <div className="flex items-center space-x-1">
                  <div className="w-2 h-2 bg-warning-500 rounded-full"></div>
                  <span className="text-secondary-600">
                    {gameState.alternative_outcomes}
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </header>
  );
};
