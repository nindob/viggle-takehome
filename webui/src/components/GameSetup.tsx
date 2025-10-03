import React, { useState } from 'react';
import { Sparkles, User, Globe } from 'lucide-react';

interface GameSetupProps {
  onStartGame: (worldSetting: string, playerName?: string) => Promise<void>;
  onContinueGame?: () => Promise<void>;
  hasExistingSession?: boolean;
}

export const GameSetup: React.FC<GameSetupProps> = ({ onStartGame, onContinueGame, hasExistingSession }) => {
  const [worldSetting, setWorldSetting] = useState('');
  const [playerName, setPlayerName] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!worldSetting.trim()) return;

    setIsLoading(true);
    try {
      await onStartGame(
        worldSetting.trim(),
        playerName.trim() || undefined
      );
    } finally {
      setIsLoading(false);
    }
  };

  const exampleSettings = [
    'A cyberpunk city where corporations control everything',
    'A medieval fantasy kingdom on the brink of war',
    'A post-apocalyptic wasteland with scattered settlements',
    'A space station orbiting a mysterious planet',
    'A Victorian-era steampunk city with airships',
    'A magical academy hidden in the mountains',
  ];

  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center mb-8">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-100 rounded-full mb-4">
          <Sparkles className="h-8 w-8 text-primary-600" />
        </div>
        <h1 className="text-4xl font-bold text-gradient mb-4">
          Create Your Adventure
        </h1>
        <p className="text-xl text-secondary-600 max-w-2xl mx-auto">
          Describe the world you want to explore, and our AI will generate a unique 
          story with characters, challenges, and opportunities for you to navigate.
        </p>
      </div>

      {hasExistingSession && (
        <div className="card bg-blue-50 border-blue-200 mb-6">
          <div className="text-center">
            <h2 className="text-lg font-bold text-blue-900 mb-2">Continue Previous Game?</h2>
            <p className="text-blue-700 mb-4">You have a saved game session. Would you like to continue or start fresh?</p>
            <div className="space-x-4">
              <button
                onClick={onContinueGame}
                disabled={isLoading}
                className="btn btn-primary"
              >
                Continue Game
              </button>
              <button
                onClick={() => {
                  localStorage.removeItem('viggle-rpg-session');
                  window.location.reload();
                }}
                disabled={isLoading}
                className="btn btn-secondary"
              >
                Start Fresh
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="grid lg:grid-cols-2 gap-8">
        <div className="card">
          <h2 className="text-2xl font-bold text-secondary-900 mb-6 flex items-center">
            <Globe className="h-6 w-6 text-primary-600 mr-3" />
            World Setting
          </h2>
          
          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label htmlFor="world-setting" className="block text-sm font-medium text-secondary-700 mb-2">
                Describe your world
              </label>
              <textarea
                id="world-setting"
                value={worldSetting}
                onChange={(e) => setWorldSetting(e.target.value)}
                placeholder="e.g., A cyberpunk city where corporations control everything, or A medieval fantasy kingdom on the brink of war..."
                className="textarea h-32"
                required
                disabled={isLoading}
              />
              <p className="text-sm text-secondary-500 mt-2">
                Be creative! The more detail you provide, the richer your world will be.
              </p>
            </div>

            <div>
              <label htmlFor="player-name" className="block text-sm font-medium text-secondary-700 mb-2">
                <User className="h-4 w-4 inline mr-2" />
                Character Name (Optional)
              </label>
              <input
                id="player-name"
                type="text"
                value={playerName}
                onChange={(e) => setPlayerName(e.target.value)}
                placeholder="Enter your character's name..."
                className="input"
                disabled={isLoading}
              />
            </div>

            <button
              type="submit"
              disabled={!worldSetting.trim() || isLoading}
              className="btn btn-primary w-full flex items-center justify-center space-x-2"
            >
              {isLoading ? (
                <>
                  <div className="loading-spinner"></div>
                  <span>Generating Your World...</span>
                </>
              ) : (
                <>
                  <Sparkles className="h-5 w-5" />
                  <span>Start Adventure</span>
                </>
              )}
            </button>
          </form>
        </div>

        <div className="space-y-6">
          <div className="card">
            <h3 className="text-lg font-semibold text-secondary-900 mb-4">
              Example World Settings
            </h3>
            <div className="space-y-3">
              {exampleSettings.map((example, index) => (
                <button
                  key={index}
                  onClick={() => setWorldSetting(example)}
                  className="w-full text-left p-3 rounded-lg border border-secondary-200 hover:border-primary-300 hover:bg-primary-50 transition-colors text-sm text-secondary-700"
                  disabled={isLoading}
                >
                  {example}
                </button>
              ))}
            </div>
          </div>

          <div className="card bg-primary-50 border-primary-200">
            <h3 className="text-lg font-semibold text-primary-900 mb-3">
              How It Works
            </h3>
            <ul className="space-y-2 text-sm text-primary-800">
              <li className="flex items-start">
                <div className="w-2 h-2 bg-primary-600 rounded-full mt-2 mr-3 flex-shrink-0"></div>
                <span>AI generates a unique world, characters, and initial scenario</span>
              </li>
              <li className="flex items-start">
                <div className="w-2 h-2 bg-primary-600 rounded-full mt-2 mr-3 flex-shrink-0"></div>
                <span>Engage in free-form conversations with NPCs</span>
              </li>
              <li className="flex items-start">
                <div className="w-2 h-2 bg-primary-600 rounded-full mt-2 mr-3 flex-shrink-0"></div>
                <span>Your persuasion skills determine story outcomes</span>
              </li>
              <li className="flex items-start">
                <div className="w-2 h-2 bg-primary-600 rounded-full mt-2 mr-3 flex-shrink-0"></div>
                <span>Experience branching narratives based on your choices</span>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};
