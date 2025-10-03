import React, { createContext, useContext, ReactNode } from 'react';
import { GameStateResponse } from '../api';

interface GameContextType {
  gameState: GameStateResponse;
  processTurn: (message: string) => Promise<void>;
  endGame: () => Promise<void>;
}

const GameContext = createContext<GameContextType | undefined>(undefined);

interface GameProviderProps {
  children: ReactNode;
  value: GameContextType;
}

export const GameProvider: React.FC<GameProviderProps> = ({ children, value }) => {
  return (
    <GameContext.Provider value={value}>
      {children}
    </GameContext.Provider>
  );
};

export const useGame = (): GameContextType => {
  const context = useContext(GameContext);
  if (context === undefined) {
    throw new Error('useGame must be used within a GameProvider');
  }
  return context;
};
