import React, { useState, useRef, useEffect } from 'react';
import { Send, MessageSquare, User, Bot, Target, AlertTriangle, Clock, History, TrendingUp, Award, X, Plus, Minus, Globe, BarChart3 } from 'lucide-react';
import { useGame } from '../contexts/GameContext';
import { ConversationMessage } from '../api';
import { DecisionAnalytics } from './DecisionAnalytics';

export const GameInterface: React.FC = () => {
  const { gameState, processTurn } = useGame();
  const [message, setMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [showOutcomes, setShowOutcomes] = useState(false);
  const [showHistory, setShowHistory] = useState(false);
  const [showAnalytics, setShowAnalytics] = useState(false);
  const [localMessages, setLocalMessages] = useState<ConversationMessage[]>(gameState.conversation_history || []);
  const [previousStats, setPreviousStats] = useState({
    persuasion_successes: gameState.persuasion_successes,
    persuasion_failures: gameState.persuasion_failures,
    relationship: gameState.current_npc?.relationship_with_player || 0
  });
  const [statChanges, setStatChanges] = useState<{type: string, change: number, label: string}[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  // Sync local messages with game state - but preserve immediate messages
  useEffect(() => {
    // Only update if game state has more messages than local (new NPC response)
    if (gameState.conversation_history.length > localMessages.length) {
      setLocalMessages([...gameState.conversation_history]);
    }
  }, [gameState.conversation_history, localMessages.length]);

  // Track stat changes
  useEffect(() => {
    const newChanges: {type: string, change: number, label: string}[] = [];

    const successChange = gameState.persuasion_successes - previousStats.persuasion_successes;
    const failureChange = gameState.persuasion_failures - previousStats.persuasion_failures;
    const relationshipChange = (gameState.current_npc?.relationship_with_player || 0) - previousStats.relationship;

    if (successChange > 0) {
      newChanges.push({type: 'success', change: successChange, label: 'Persuasion Success'});
    }
    if (failureChange > 0) {
      newChanges.push({type: 'failure', change: failureChange, label: 'Persuasion Failure'});
    }
    if (Math.abs(relationshipChange) > 0.01) {
      newChanges.push({
        type: relationshipChange > 0 ? 'relationship_up' : 'relationship_down',
        change: relationshipChange,
        label: 'Relationship'
      });
    }

    if (newChanges.length > 0) {
      setStatChanges(newChanges);
      // Auto-hide after 5 seconds
      setTimeout(() => setStatChanges([]), 5000);
    }

    setPreviousStats({
      persuasion_successes: gameState.persuasion_successes,
      persuasion_failures: gameState.persuasion_failures,
      relationship: gameState.current_npc?.relationship_with_player || 0
    });
  }, [gameState.persuasion_successes, gameState.persuasion_failures, gameState.current_npc?.relationship_with_player]);

  useEffect(() => {
    scrollToBottom();
  }, [localMessages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim() || isLoading) return;

    const messageToSend = message.trim();
    setMessage('');

    // Immediately add player message to local state for instant feedback
    const playerMessage: ConversationMessage = {
      speaker: 'player',
      content: messageToSend,
      timestamp: new Date().toISOString()
    };
    setLocalMessages(prev => [...prev, playerMessage]);

    // Add a temporary "typing" indicator for NPC
    const typingMessage: ConversationMessage = {
      speaker: 'npc',
      content: '...',
      timestamp: new Date().toISOString()
    };
    setTimeout(() => {
      setLocalMessages(prev => [...prev, typingMessage]);
    }, 500);

    try {
      setIsLoading(true);
      await processTurn(messageToSend);
      // Remove typing indicator and let game state sync handle the real response
      setLocalMessages(prev => prev.filter(msg => msg.content !== '...'));
    } catch (error) {
      console.error('Failed to process turn:', error);
      // Remove both failed message and typing indicator
      setLocalMessages(prev => prev.filter(msg => msg.content !== messageToSend && msg.content !== '...'));
    } finally {
      setIsLoading(false);
    }
  };

  const getOutcomeIcon = (outcome: string) => {
    switch (outcome) {
      case 'success':
        return <div className="w-3 h-3 bg-success-500 rounded-full"></div>;
      case 'failure':
        return <div className="w-3 h-3 bg-danger-500 rounded-full"></div>;
      case 'alternative':
        return <div className="w-3 h-3 bg-warning-500 rounded-full"></div>;
      default:
        return null;
    }
  };

  const getOutcomeColor = (outcome: string) => {
    switch (outcome) {
      case 'success':
        return 'border-success-200 bg-success-50';
      case 'failure':
        return 'border-danger-200 bg-danger-50';
      case 'alternative':
        return 'border-warning-200 bg-warning-50';
      default:
        return 'border-secondary-200 bg-white';
    }
  };

  const getTurnHistory = () => {
    return gameState.game_log.map((entry, index) => ({
      id: index,
      text: entry,
      turn: Math.floor(index / 2) + 1
    }));
  };

  const getSuccessRate = () => {
    const total = gameState.persuasion_successes + gameState.persuasion_failures + gameState.alternative_outcomes;
    return total > 0 ? Math.round((gameState.persuasion_successes / total) * 100) : 0;
  };

  const getPossibleOutcomes = () => {
    return [
      {
        type: 'success',
        title: 'Persuasion Success',
        description: 'You successfully convince the NPC to agree with your perspective or take the action you want.',
        icon: '✅',
        color: 'text-success-600'
      },
      {
        type: 'failure',
        title: 'Persuasion Failure',
        description: 'The NPC resists your persuasion attempt and maintains their position, potentially creating conflict.',
        icon: '❌',
        color: 'text-danger-600'
      },
      {
        type: 'alternative',
        title: 'Alternative Outcome',
        description: 'An unexpected twist occurs - a compromise, new information, or unforeseen consequence changes the situation.',
        icon: '🔄',
        color: 'text-warning-600'
      }
    ];
  };

  if (!gameState.current_scenario || !gameState.current_npc) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="card text-center">
          <div className="text-6xl mb-4">🎮</div>
          <h2 className="text-2xl font-bold text-secondary-900 mb-2">
            Game Loading...
          </h2>
          <p className="text-secondary-600">
            Preparing your adventure...
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto">
      {/* Header with stats and controls */}
      <div className="mb-6 flex justify-between items-center">
        <div className="flex items-center space-x-4">
          <h1 className="text-2xl font-bold text-secondary-900">
            {gameState.world.name}
          </h1>
          <div className="flex items-center space-x-2 text-sm text-secondary-600">
            <Award className="h-4 w-4" />
            <span>Turn {gameState.current_turn}/{gameState.max_turns}</span>
            <span>•</span>
            <span>Success Rate: {getSuccessRate()}%</span>
          </div>
        </div>
        <div className="flex space-x-2">
          <button
            onClick={() => setShowOutcomes(!showOutcomes)}
            className="btn btn-secondary flex items-center space-x-2"
          >
            <TrendingUp className="h-4 w-4" />
            <span>Outcomes</span>
          </button>
          <button
            onClick={() => setShowHistory(!showHistory)}
            className="btn btn-secondary flex items-center space-x-2"
          >
            <History className="h-4 w-4" />
            <span>History</span>
          </button>

          <button
            onClick={() => setShowAnalytics(true)}
            className="btn btn-primary flex items-center space-x-2"
          >
            <BarChart3 className="h-4 w-4" />
            <span>Analytics</span>
          </button>
        </div>
      </div>

      {/* Stat Change Notifications */}
      {statChanges.length > 0 && (
        <div className="fixed top-20 right-4 z-50 space-y-2">
          {statChanges.map((change, index) => (
            <div
              key={index}
              className={`animate-slide-up px-4 py-2 rounded-lg shadow-lg border ${
                change.type === 'success' ? 'bg-success-50 border-success-200 text-success-800' :
                change.type === 'failure' ? 'bg-danger-50 border-danger-200 text-danger-800' :
                change.type === 'relationship_up' ? 'bg-blue-50 border-blue-200 text-blue-800' :
                'bg-orange-50 border-orange-200 text-orange-800'
              }`}
            >
              <div className="flex items-center space-x-2">
                {change.type === 'success' && <TrendingUp className="h-4 w-4" />}
                {change.type === 'failure' && <AlertTriangle className="h-4 w-4" />}
                {change.type.includes('relationship') && <User className="h-4 w-4" />}
                <span className="text-sm font-medium">
                  {change.label} {change.type.includes('relationship') ?
                    (change.change > 0 ? '+' : '') + Math.round(change.change * 100) + '%' :
                    '+' + change.change
                  }
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="grid lg:grid-cols-3 gap-6 items-start">
        {/* Left Column - Scenario Info */}
        <div className="lg:col-span-1 space-y-4 h-auto min-w-0">
          {/* Game Hook Card - Show at start */}
          {gameState.current_turn === 1 && (
            <div className="card bg-primary-50 border-primary-200 mb-4">
              <h2 className="text-lg font-bold text-primary-900 mb-3">
                🎭 Setting the Scene
              </h2>
              <p className="text-primary-800 text-sm leading-relaxed">
                {/* We'll need to pass game_hook from the API */}
                Welcome to {gameState.world.name}! {gameState.world.description}
              </p>
            </div>
          )}

          {/* Scenario Card */}
          <div className="card h-auto min-h-fit overflow-visible transition-all duration-300 ease-in-out">
            <h2 className="text-xl font-bold text-secondary-900 mb-4 flex items-center">
              <Target className="h-5 w-5 text-primary-600 mr-2" />
              Current Situation
            </h2>
            <div className="space-y-4">
              <div>
                <h3 className="font-semibold text-secondary-800 mb-2">
                  {gameState.current_scenario.title}
                </h3>
                <p className="text-secondary-600 text-sm whitespace-normal break-words leading-relaxed min-h-fit w-full">
                  {gameState.current_scenario.description}
                </p>
              </div>

              <div className="p-3 bg-danger-50 border border-danger-200 rounded-lg h-auto min-h-fit overflow-visible">
                <h4 className="font-medium text-danger-800 mb-1 flex items-center">
                  <AlertTriangle className="h-4 w-4 mr-1" />
                  Your Choice
                </h4>
                <p className="text-danger-700 text-sm font-medium whitespace-normal break-words leading-relaxed min-h-fit w-full">
                  {gameState.current_scenario.current_dilemma}
                </p>
              </div>

              <div className="grid grid-cols-1 gap-2">
                <div className="p-2 bg-warning-50 border border-warning-200 rounded h-auto min-h-fit overflow-visible">
                  <span className="text-xs font-medium text-warning-800 block mb-1">Stakes:</span>
                  <p className="text-warning-700 text-xs whitespace-normal break-words leading-relaxed min-h-fit w-full">
                    {gameState.current_scenario.stakes}
                  </p>
                </div>

                {gameState.current_scenario.time_pressure && (
                  <div className="p-2 bg-secondary-50 border border-secondary-200 rounded h-auto min-h-fit overflow-visible">
                    <span className="text-xs font-medium text-secondary-800 block mb-1">Urgency:</span>
                    <p className="text-secondary-700 text-xs whitespace-normal break-words leading-relaxed min-h-fit w-full">
                      {gameState.current_scenario.time_pressure}
                    </p>
                  </div>
                )}
              </div>
              
              {gameState.current_scenario.environmental_factors.length > 0 && (
                <div>
                  <h4 className="font-medium text-secondary-800 mb-2">
                    Environmental Factors
                  </h4>
                  <div className="flex flex-wrap gap-2">
                    {gameState.current_scenario.environmental_factors.map((factor, index) => (
                      <span key={index} className="badge badge-info">
                        {factor}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* NPC Card */}
          <div className="card h-auto min-h-fit overflow-visible transition-all duration-300 ease-in-out">
            <h2 className="text-xl font-bold text-secondary-900 mb-4 flex items-center">
              <User className="h-5 w-5 text-primary-600 mr-2" />
              {gameState.current_npc.name}
            </h2>
            <div className="space-y-4">
              <div>
                <h4 className="font-medium text-secondary-800 mb-1">Description</h4>
                <p className="text-secondary-600 text-sm whitespace-normal break-words leading-relaxed min-h-fit w-full">
                  {gameState.current_npc.description}
                </p>
              </div>

              <div>
                <h4 className="font-medium text-secondary-800 mb-1">Personality</h4>
                <p className="text-secondary-600 text-sm whitespace-normal break-words leading-relaxed min-h-fit w-full">
                  {gameState.current_npc.personality}
                </p>
              </div>

              <div>
                <h4 className="font-medium text-secondary-800 mb-1">Current Mood</h4>
                <p className="text-secondary-600 text-sm whitespace-normal break-words leading-relaxed">
                  {gameState.current_npc.current_mood}
                </p>
              </div>
              
              <div>
                <h4 className="font-medium text-secondary-800 mb-1">Relationship</h4>
                <div className="flex items-center space-x-2">
                  <div className="flex-1 bg-secondary-200 rounded-full h-2">
                    <div 
                      className={`h-2 rounded-full ${
                        gameState.current_npc.relationship_with_player > 0.3 
                          ? 'bg-success-500' 
                          : gameState.current_npc.relationship_with_player < -0.3 
                          ? 'bg-danger-500' 
                          : 'bg-warning-500'
                      }`}
                      style={{ 
                        width: `${Math.abs(gameState.current_npc.relationship_with_player) * 100}%` 
                      }}
                    ></div>
                  </div>
                  <span className="text-sm text-secondary-600">
                    {gameState.current_npc.relationship_with_player > 0.3 
                      ? 'Friendly' 
                      : gameState.current_npc.relationship_with_player < -0.3 
                      ? 'Hostile' 
                      : 'Neutral'}
                  </span>
                </div>
              </div>
              
              {gameState.current_npc.goals.length > 0 && (
                <div>
                  <h4 className="font-medium text-secondary-800 mb-1">Goals</h4>
                  <ul className="text-secondary-600 text-sm space-y-1">
                    {gameState.current_npc.goals.map((goal, index) => (
                      <li key={index} className="flex items-start">
                        <div className="w-1.5 h-1.5 bg-primary-500 rounded-full mt-2 mr-2 flex-shrink-0"></div>
                        {goal}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              
              {gameState.current_npc.fears.length > 0 && (
                <div>
                  <h4 className="font-medium text-secondary-800 mb-1">Fears</h4>
                  <ul className="text-secondary-600 text-sm space-y-1">
                    {gameState.current_npc.fears.map((fear, index) => (
                      <li key={index} className="flex items-start">
                        <div className="w-1.5 h-1.5 bg-danger-500 rounded-full mt-2 mr-2 flex-shrink-0"></div>
                        {fear}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Center Column - Chat Interface */}
        <div className="lg:col-span-1">
          <div className="card h-auto min-h-fit flex flex-col overflow-visible transition-all duration-300 ease-in-out">
            <div className="flex items-center justify-between p-4 border-b border-secondary-200">
              <div className="flex items-center space-x-3">
                <Bot className="h-8 w-8 text-primary-600" />
                <div>
                  <h2 className="font-semibold text-secondary-900">{gameState.current_npc?.name}</h2>
                  <p className="text-sm text-secondary-600">{gameState.current_npc?.current_mood}</p>
                </div>
              </div>
              <div className="text-sm text-secondary-500">
                Turn {gameState.current_turn}
              </div>
            </div>

            {/* Messages - Phone-like chat */}
            <div className="flex-1 p-4 space-y-3 bg-secondary-25 overflow-visible">
              {localMessages.map((msg, index) => (
                <div
                  key={index}
                  className={`flex ${msg.speaker === 'player' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-[75%] px-4 py-3 rounded-2xl ${
                      msg.speaker === 'player'
                        ? 'bg-primary-600 text-white rounded-br-md'
                        : 'bg-white text-secondary-900 rounded-bl-md shadow-sm border border-secondary-100'
                    }`}
                  >
                    <p className="text-sm leading-relaxed whitespace-normal break-words">{msg.content}</p>
                    <div className={`text-xs mt-1 ${
                      msg.speaker === 'player' ? 'text-primary-100' : 'text-secondary-400'
                    }`}>
                      {new Date(msg.timestamp).toLocaleTimeString([], {
                        hour: '2-digit',
                        minute: '2-digit'
                      })}
                    </div>
                  </div>
                </div>
              ))}
              
              {isLoading && (
                <div className="flex justify-start">
                  <div className="bg-white text-secondary-900 px-4 py-3 rounded-2xl rounded-bl-md shadow-sm border border-secondary-100">
                    <div className="flex items-center space-x-2">
                      <span className="text-sm text-secondary-600">
                        {gameState.current_npc?.name} is thinking...
                      </span>
                    </div>
                    <div className="flex space-x-1 mt-2">
                      <div className="w-2 h-2 bg-secondary-400 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-secondary-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                      <div className="w-2 h-2 bg-secondary-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>
            
            {/* Message Input - Phone-like */}
            <div className="p-4 border-t border-secondary-200 bg-white">
              <form onSubmit={handleSubmit} className="flex items-center space-x-3">
                <div className="flex-1 relative">
                  <input
                    type="text"
                    value={message}
                    onChange={(e) => setMessage(e.target.value)}
                    placeholder="Type your response..."
                    className="w-full px-4 py-3 pr-12 rounded-full border border-secondary-300 focus:border-primary-500 focus:ring-1 focus:ring-primary-500 focus:outline-none"
                    disabled={isLoading}
                  />
                  <button
                    type="submit"
                    disabled={!message.trim() || isLoading}
                    className="absolute right-2 top-1/2 transform -translate-y-1/2 w-8 h-8 bg-primary-600 text-white rounded-full flex items-center justify-center hover:bg-primary-700 disabled:bg-secondary-300 disabled:cursor-not-allowed transition-colors"
                  >
                    <Send className="h-4 w-4" />
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>

        {/* Right Column - Info Panels */}
        <div className="lg:col-span-1 space-y-4 h-auto min-w-0">
          {/* Stats Panel */}
          <div className="card h-auto min-h-fit overflow-visible transition-all duration-300 ease-in-out">
            <h3 className="font-semibold text-secondary-900 mb-3 flex items-center">
              <Award className="h-4 w-4 text-primary-600 mr-2" />
              Performance
            </h3>
            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-sm text-secondary-600">Successes</span>
                <span className="font-medium text-success-600">{gameState.persuasion_successes}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-secondary-600">Failures</span>
                <span className="font-medium text-danger-600">{gameState.persuasion_failures}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-secondary-600">Alternatives</span>
                <span className="font-medium text-warning-600">{gameState.alternative_outcomes}</span>
              </div>
              <div className="pt-2 border-t border-secondary-200">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium text-secondary-700">Success Rate</span>
                  <span className="font-bold text-primary-600">{getSuccessRate()}%</span>
                </div>
              </div>
            </div>
          </div>

          {/* NPC Relationship */}
          <div className="card h-auto min-h-fit overflow-visible transition-all duration-300 ease-in-out">
            <h3 className="font-semibold text-secondary-900 mb-3">
              Relationship with {gameState.current_npc?.name}
            </h3>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-secondary-600">Status</span>
                <span className={`font-medium ${
                  gameState.current_npc?.relationship_with_player > 0.3
                    ? 'text-success-600'
                    : gameState.current_npc?.relationship_with_player < -0.3
                    ? 'text-danger-600'
                    : 'text-warning-600'
                }`}>
                  {gameState.current_npc?.relationship_with_player > 0.3
                    ? 'Friendly'
                    : gameState.current_npc?.relationship_with_player < -0.3
                    ? 'Hostile'
                    : 'Neutral'}
                </span>
              </div>
              <div className="w-full bg-secondary-200 rounded-full h-2">
                <div
                  className={`h-2 rounded-full transition-all duration-300 ${
                    gameState.current_npc?.relationship_with_player > 0.3
                      ? 'bg-success-500'
                      : gameState.current_npc?.relationship_with_player < -0.3
                      ? 'bg-danger-500'
                      : 'bg-warning-500'
                  }`}
                  style={{
                    width: `${Math.abs(gameState.current_npc?.relationship_with_player || 0) * 100}%`
                  }}
                ></div>
              </div>
            </div>
          </div>

          {/* Turn Context Panel */}
          {gameState.current_turn > 1 && (
            <div className="card h-auto min-h-fit overflow-visible transition-all duration-300 ease-in-out">
              <h3 className="font-semibold text-secondary-900 mb-3 flex items-center">
                <History className="h-4 w-4 text-primary-600 mr-2" />
                Previous Turn Impact
              </h3>
              <div className="text-sm text-secondary-600 space-y-2">
                <p className="whitespace-normal break-words leading-relaxed">
                  <span className="font-medium">Last Action:</span> Your previous choice led to{' '}
                  {gameState.persuasion_successes > 0 && 'a successful persuasion'}
                  {gameState.persuasion_failures > 0 && 'resistance from the NPC'}
                  {gameState.alternative_outcomes > 0 && 'an unexpected outcome'}
                </p>
                <p className="whitespace-normal break-words leading-relaxed">
                  <span className="font-medium">Consequence:</span> The situation has evolved based on your approach.
                </p>
              </div>
            </div>
          )}

          {/* Decision Analysis Panel */}
          <div className="card h-auto min-h-fit overflow-visible transition-all duration-300 ease-in-out">
            <h3 className="font-semibold text-secondary-900 mb-3 flex items-center">
              <Target className="h-4 w-4 text-primary-600 mr-2" />
              Strategy Tips
            </h3>
            <div className="space-y-2 text-sm text-secondary-600">
              <div className="p-2 bg-blue-50 rounded border-l-2 border-blue-300 h-auto min-h-fit overflow-visible">
                <strong>💡 Tip:</strong> <span className="whitespace-normal break-words">Consider the NPC's mood when crafting your response.</span>
              </div>
              <div className="p-2 bg-green-50 rounded border-l-2 border-green-300 h-auto min-h-fit overflow-visible">
                <strong>🎯 Goal:</strong> <span className="whitespace-normal break-words">Build rapport while addressing their concerns.</span>
              </div>
              <div className="p-2 bg-orange-50 rounded border-l-2 border-orange-300 h-auto min-h-fit overflow-visible">
                <strong>⚡ Urgency:</strong> <span className="whitespace-normal break-words">{gameState.current_scenario.time_pressure || 'Take time to consider your words carefully.'}</span>
              </div>
            </div>
          </div>

          {/* World Context Panel */}
          <div className="card h-auto min-h-fit overflow-visible transition-all duration-300 ease-in-out">
            <h3 className="font-semibold text-secondary-900 mb-3 flex items-center">
              <Globe className="h-4 w-4 text-primary-600 mr-2" />
              World Context
            </h3>
            <div className="space-y-2">
              <div className="text-sm">
                <span className="font-medium text-secondary-700">Setting:</span>
                <p className="text-secondary-600 mt-1 whitespace-normal break-words leading-relaxed">{gameState.world.name}</p>
              </div>
              <div className="text-sm">
                <span className="font-medium text-secondary-700">Current Location:</span>
                <p className="text-secondary-600 mt-1 whitespace-normal break-words leading-relaxed">{gameState.world.current_location}</p>
              </div>
              {gameState.current_scenario.environmental_factors.length > 0 && (
                <div className="text-sm">
                  <span className="font-medium text-secondary-700">Factors:</span>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {gameState.current_scenario.environmental_factors.map((factor, index) => (
                      <span key={index} className="px-2 py-1 bg-secondary-100 text-secondary-700 rounded text-xs whitespace-normal break-words">
                        {factor}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Outcome Preview Modal */}
      {showOutcomes && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg max-w-2xl w-full max-h-[80vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-bold text-secondary-900">Possible Outcomes</h2>
                <button
                  onClick={() => setShowOutcomes(false)}
                  className="text-secondary-400 hover:text-secondary-600"
                >
                  <X className="h-6 w-6" />
                </button>
              </div>
              <p className="text-secondary-600 mb-6">
                Every response you give will be evaluated and result in one of these outcomes:
              </p>
              <div className="space-y-4">
                {getPossibleOutcomes().map((outcome, index) => (
                  <div key={index} className="border border-secondary-200 rounded-lg p-4">
                    <div className="flex items-center space-x-3 mb-2">
                      <span className="text-2xl">{outcome.icon}</span>
                      <h3 className={`font-semibold ${outcome.color}`}>{outcome.title}</h3>
                    </div>
                    <p className="text-secondary-600 text-sm">{outcome.description}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* History Modal */}
      {showHistory && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg max-w-2xl w-full max-h-[80vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-bold text-secondary-900">Turn History</h2>
                <button
                  onClick={() => setShowHistory(false)}
                  className="text-secondary-400 hover:text-secondary-600"
                >
                  <X className="h-6 w-6" />
                </button>
              </div>
              <div className="space-y-3">
                {getTurnHistory().map((entry, index) => (
                  <div key={index} className="border-l-4 border-primary-500 pl-4 py-2">
                    <div className="text-sm font-medium text-secondary-900">
                      Turn {entry.turn}
                    </div>
                    <div className="text-sm text-secondary-600">{entry.text}</div>
                  </div>
                ))}
                {getTurnHistory().length === 0 && (
                  <p className="text-secondary-500 text-center py-8">No history yet. Start playing to see your progress!</p>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Decision Analytics Modal */}
      <DecisionAnalytics
        gameState={gameState}
        isOpen={showAnalytics}
        onClose={() => setShowAnalytics(false)}
      />
    </div>
  );
};
