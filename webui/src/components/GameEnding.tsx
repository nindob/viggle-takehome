import React from 'react';
import { Trophy, RotateCcw, BarChart3, CheckCircle, XCircle, AlertCircle } from 'lucide-react';
import { EndingResponse } from '../api';

interface GameEndingProps {
  ending: EndingResponse;
  onNewGame: () => void;
}

export const GameEnding: React.FC<GameEndingProps> = ({ ending, onNewGame }) => {
  const getEndingIcon = (endingType: string) => {
    switch (endingType) {
      case 'victory':
        return <Trophy className="h-16 w-16 text-success-600" />;
      case 'partial_success':
        return <CheckCircle className="h-16 w-16 text-warning-600" />;
      case 'failure':
        return <XCircle className="h-16 w-16 text-danger-600" />;
      case 'tragic':
        return <XCircle className="h-16 w-16 text-danger-600" />;
      case 'mysterious':
        return <AlertCircle className="h-16 w-16 text-primary-600" />;
      default:
        return <Trophy className="h-16 w-16 text-secondary-600" />;
    }
  };

  const getEndingColor = (endingType: string) => {
    switch (endingType) {
      case 'victory':
        return 'border-success-200 bg-success-50';
      case 'partial_success':
        return 'border-warning-200 bg-warning-50';
      case 'failure':
        return 'border-danger-200 bg-danger-50';
      case 'tragic':
        return 'border-danger-200 bg-danger-50';
      case 'mysterious':
        return 'border-primary-200 bg-primary-50';
      default:
        return 'border-secondary-200 bg-secondary-50';
    }
  };

  const getEndingTitle = (endingType: string) => {
    switch (endingType) {
      case 'victory':
        return 'Victory!';
      case 'partial_success':
        return 'Partial Success';
      case 'failure':
        return 'Failure';
      case 'tragic':
        return 'Tragic Ending';
      case 'mysterious':
        return 'Mysterious Conclusion';
      default:
        return 'Game Complete';
    }
  };

  const stats = ending.final_statistics;
  const totalOutcomes = stats.persuasion_successes + stats.persuasion_failures + stats.alternative_outcomes;
  const successRate = totalOutcomes > 0 ? (stats.persuasion_successes / totalOutcomes) * 100 : 0;

  return (
    <div className="max-w-4xl mx-auto">
      <div className={`card ${getEndingColor(ending.ending_type)}`}>
        <div className="text-center mb-8">
          <div className="flex justify-center mb-4">
            {getEndingIcon(ending.ending_type)}
          </div>
          <h1 className="text-4xl font-bold text-secondary-900 mb-2">
            {getEndingTitle(ending.ending_type)}
          </h1>
          <p className="text-xl text-secondary-600">
            Your adventure has come to an end
          </p>
        </div>

        <div className="prose prose-lg max-w-none mb-8">
          <p className="text-secondary-700 leading-relaxed">
            {ending.ending_description}
          </p>
        </div>

        {ending.reasons.length > 0 && (
          <div className="mb-8">
            <h2 className="text-2xl font-bold text-secondary-900 mb-4">
              Ending Conditions
            </h2>
            <div className="space-y-2">
              {ending.reasons.map((reason, index) => (
                <div key={index} className="flex items-start space-x-3 p-3 bg-white rounded-lg border border-secondary-200">
                  <div className="w-2 h-2 bg-primary-500 rounded-full mt-2 flex-shrink-0"></div>
                  <span className="text-secondary-700">{reason}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="grid md:grid-cols-2 gap-6 mb-8">
          <div className="card">
            <h3 className="text-xl font-bold text-secondary-900 mb-4 flex items-center">
              <BarChart3 className="h-5 w-5 text-primary-600 mr-2" />
              Final Statistics
            </h3>
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-secondary-600">Total Turns</span>
                <span className="font-semibold text-secondary-900">{stats.total_turns}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-secondary-600">Success Rate</span>
                <span className="font-semibold text-success-600">
                  {successRate.toFixed(1)}%
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-secondary-600">Persuasion Successes</span>
                <span className="font-semibold text-success-600">
                  {stats.persuasion_successes}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-secondary-600">Persuasion Failures</span>
                <span className="font-semibold text-danger-600">
                  {stats.persuasion_failures}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-secondary-600">Alternative Outcomes</span>
                <span className="font-semibold text-warning-600">
                  {stats.alternative_outcomes}
                </span>
              </div>
            </div>
          </div>

          <div className="card">
            <h3 className="text-xl font-bold text-secondary-900 mb-4">
              Game Summary
            </h3>
            <div className="space-y-3">
              <div className="flex items-center space-x-2">
                <div className="w-3 h-3 bg-success-500 rounded-full"></div>
                <span className="text-secondary-600">
                  {stats.persuasion_successes} Successful Persuasion{stats.persuasion_successes !== 1 ? 's' : ''}
                </span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-3 h-3 bg-danger-500 rounded-full"></div>
                <span className="text-secondary-600">
                  {stats.persuasion_failures} Failed Attempt{stats.persuasion_failures !== 1 ? 's' : ''}
                </span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-3 h-3 bg-warning-500 rounded-full"></div>
                <span className="text-secondary-600">
                  {stats.alternative_outcomes} Alternative Outcome{stats.alternative_outcomes !== 1 ? 's' : ''}
                </span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-3 h-3 bg-primary-500 rounded-full"></div>
                <span className="text-secondary-600">
                  {stats.total_turns} Total Turn{stats.total_turns !== 1 ? 's' : ''}
                </span>
              </div>
            </div>
          </div>
        </div>

        <div className="text-center">
          <button
            onClick={onNewGame}
            className="btn btn-primary text-lg px-8 py-3 flex items-center space-x-2 mx-auto"
          >
            <RotateCcw className="h-5 w-5" />
            <span>Start New Adventure</span>
          </button>
        </div>
      </div>
    </div>
  );
};
