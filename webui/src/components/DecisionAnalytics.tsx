import React, { useState, useEffect } from 'react';
import { TrendingUp, TrendingDown, Target, BarChart3, X, ChevronRight, Loader2 } from 'lucide-react';

interface DecisionOption {
  choice: string;
  predicted_outcome: 'success' | 'failure' | 'alternative';
  relationship_change: number;
  success_probability: number;
  consequences: string[];
  description: string;
}


interface DecisionAnalyticsProps {
  gameState: any;
  isOpen: boolean;
  onClose: () => void;
}

export const DecisionAnalytics: React.FC<DecisionAnalyticsProps> = ({
  gameState,
  isOpen,
  onClose
}) => {
  const [selectedTurn, setSelectedTurn] = useState<number | null>(null);
  const [viewMode, setViewMode] = useState<'outcomes' | 'history'>('outcomes');
  const [analyticsData, setAnalyticsData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (isOpen && gameState) {
      fetchAnalyticsData();
    }
  }, [isOpen, gameState]);

  const fetchAnalyticsData = async () => {
    setLoading(true);
    try {
      // Get session ID from localStorage or gameState
      const sessionId = localStorage.getItem('viggle-rpg-session');
      if (sessionId) {
        const response = await fetch(`/api/game/${sessionId}/decision-analytics`);
        if (response.ok) {
          const data = await response.json();
          setAnalyticsData(data);
        }
      }
    } catch (error) {
      console.error('Failed to fetch analytics data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  // Use real data from API or fallback
  const decisionHistory = analyticsData?.decision_history || [];
  const currentPredictions = analyticsData?.current_predictions || [];

  const getOutcomeColor = (outcome: string) => {
    switch (outcome) {
      case 'success': return 'text-success-600 bg-success-50';
      case 'failure': return 'text-danger-600 bg-danger-50';
      case 'alternative': return 'text-warning-600 bg-warning-50';
      default: return 'text-secondary-600 bg-secondary-50';
    }
  };

  const getOutcomeIcon = (outcome: string) => {
    switch (outcome) {
      case 'success': return <TrendingUp className="h-4 w-4" />;
      case 'failure': return <TrendingDown className="h-4 w-4" />;
      case 'alternative': return <Target className="h-4 w-4" />;
      default: return <BarChart3 className="h-4 w-4" />;
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg max-w-6xl w-full max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          {/* Header */}
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold text-secondary-900 flex items-center">
              <BarChart3 className="h-6 w-6 mr-2 text-primary-600" />
              Decision Analytics
            </h2>
            <button
              onClick={onClose}
              className="text-secondary-400 hover:text-secondary-600"
            >
              <X className="h-6 w-6" />
            </button>
          </div>

          {/* Mode Selector */}
          <div className="flex space-x-2 mb-6">
            <button
              onClick={() => setViewMode('outcomes')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                viewMode === 'outcomes'
                  ? 'bg-primary-600 text-white'
                  : 'bg-secondary-100 text-secondary-700 hover:bg-secondary-200'
              }`}
            >
              Outcome Summary
            </button>
            <button
              onClick={() => setViewMode('history')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                viewMode === 'history'
                  ? 'bg-primary-600 text-white'
                  : 'bg-secondary-100 text-secondary-700 hover:bg-secondary-200'
              }`}
            >
              Turn History
            </button>
          </div>

          {/* Overall Stats */}
          <div className="grid grid-cols-3 gap-4 mb-6">
            <div className="bg-success-50 border border-success-200 rounded-lg p-4">
              <div className="flex items-center justify-between">
                <span className="text-success-800 font-medium">Successes</span>
                <span className="text-success-600 font-bold text-2xl">{gameState.persuasion_successes}</span>
              </div>
              <p className="text-success-600 text-sm mt-1">
                {((gameState.persuasion_successes / Math.max(gameState.current_turn - 1, 1)) * 100).toFixed(0)}% success rate
              </p>
            </div>
            <div className="bg-danger-50 border border-danger-200 rounded-lg p-4">
              <div className="flex items-center justify-between">
                <span className="text-danger-800 font-medium">Failures</span>
                <span className="text-danger-600 font-bold text-2xl">{gameState.persuasion_failures}</span>
              </div>
              <p className="text-danger-600 text-sm mt-1">Learning opportunities</p>
            </div>
            <div className="bg-warning-50 border border-warning-200 rounded-lg p-4">
              <div className="flex items-center justify-between">
                <span className="text-warning-800 font-medium">Alternatives</span>
                <span className="text-warning-600 font-bold text-2xl">{gameState.alternative_outcomes}</span>
              </div>
              <p className="text-warning-600 text-sm mt-1">Creative solutions</p>
            </div>
          </div>

          {/* Loading State */}
          {loading && (
            <div className="flex items-center justify-center py-8">
              <Loader2 className="h-8 w-8 animate-spin text-primary-600" />
              <span className="ml-2 text-secondary-600">Loading analytics...</span>
            </div>
          )}

          {/* Content based on view mode */}
          {!loading && viewMode === 'outcomes' && (
            <div className="space-y-6">
              <h3 className="text-lg font-semibold text-secondary-900 mb-4">Outcome Summary</h3>

              {/* Detailed outcome breakdown */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="bg-success-50 border border-success-200 rounded-lg p-6">
                  <div className="flex items-center justify-center mb-4">
                    <TrendingUp className="h-8 w-8 text-success-600" />
                  </div>
                  <div className="text-center">
                    <div className="text-3xl font-bold text-success-700 mb-2">{gameState.persuasion_successes}</div>
                    <div className="text-success-600 font-medium mb-1">Successful Persuasions</div>
                    <div className="text-success-500 text-sm">These choices convinced the NPC</div>
                  </div>
                </div>

                <div className="bg-danger-50 border border-danger-200 rounded-lg p-6">
                  <div className="flex items-center justify-center mb-4">
                    <TrendingDown className="h-8 w-8 text-danger-600" />
                  </div>
                  <div className="text-center">
                    <div className="text-3xl font-bold text-danger-700 mb-2">{gameState.persuasion_failures}</div>
                    <div className="text-danger-600 font-medium mb-1">Failed Attempts</div>
                    <div className="text-danger-500 text-sm">NPC rejected these approaches</div>
                  </div>
                </div>

                <div className="bg-warning-50 border border-warning-200 rounded-lg p-6">
                  <div className="flex items-center justify-center mb-4">
                    <Target className="h-8 w-8 text-warning-600" />
                  </div>
                  <div className="text-center">
                    <div className="text-3xl font-bold text-warning-700 mb-2">{gameState.alternative_outcomes}</div>
                    <div className="text-warning-600 font-medium mb-1">Alternative Outcomes</div>
                    <div className="text-warning-500 text-sm">Unexpected but interesting results</div>
                  </div>
                </div>
              </div>

              {/* Success rate calculation */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-700 mb-2">
                    {((gameState.persuasion_successes / Math.max(gameState.current_turn - 1, 1)) * 100).toFixed(0)}%
                  </div>
                  <div className="text-blue-600 font-medium">Overall Success Rate</div>
                  <div className="text-blue-500 text-sm mt-1">
                    {gameState.persuasion_successes} successes out of {gameState.current_turn - 1} turns
                  </div>
                </div>
              </div>
            </div>
          )}

          {!loading && viewMode === 'history' && (
            <div className="space-y-4">
              <h3 className="text-lg font-semibold text-secondary-900 mb-4">Turn-by-Turn History</h3>
              {decisionHistory.length > 0 ? decisionHistory.map((turn: any) => (
                <div key={turn.turn_number} className="border border-secondary-200 rounded-lg p-4">
                  <div className="flex items-center justify-between mb-3">
                    <h4 className="font-medium text-secondary-900">Turn {turn.turn_number}</h4>
                    <div className={`px-3 py-1 rounded-full text-sm font-medium ${getOutcomeColor(turn.actual_outcome)}`}>
                      {getOutcomeIcon(turn.actual_outcome)}
                      <span className="ml-1 capitalize">{turn.actual_outcome}</span>
                    </div>
                  </div>

                  <div className="mb-3">
                    <span className="font-medium text-secondary-700">Your Choice: </span>
                    <span className="text-secondary-900">"{turn.player_choice}"</span>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <span className="text-sm text-secondary-600">Relationship Change:</span>
                      <div className="flex items-center">
                        <span className="text-sm font-mono">
                          {turn.relationship_before.toFixed(1)} → {turn.relationship_after.toFixed(1)}
                        </span>
                        <span className={`ml-2 text-sm ${
                          turn.relationship_after > turn.relationship_before ? 'text-success-600' : 'text-danger-600'
                        }`}>
                          ({turn.relationship_after > turn.relationship_before ? '+' : ''}{(turn.relationship_after - turn.relationship_before).toFixed(1)})
                        </span>
                      </div>
                    </div>
                    <div>
                      <span className="text-sm text-secondary-600">NPC Mood:</span>
                      <div className="text-sm">
                        <span className="text-secondary-700">{turn.npc_mood_before}</span>
                        <ChevronRight className="h-3 w-3 inline mx-1" />
                        <span className="text-secondary-900 font-medium">{turn.npc_mood_after}</span>
                      </div>
                    </div>
                  </div>
                </div>
              )) : (
                <div className="text-center py-8 text-secondary-500">
                  <BarChart3 className="h-12 w-12 mx-auto mb-2 opacity-50" />
                  <p>No decision history yet</p>
                  <p className="text-sm">Make some choices in the game to see your decision history</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};