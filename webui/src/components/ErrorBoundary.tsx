import React, { Component, ErrorInfo, ReactNode } from 'react';
import { AlertTriangle, RotateCcw } from 'lucide-react';

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
  error?: Error;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
  };

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('ErrorBoundary caught an error:', error, errorInfo);
  }

  public render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen bg-gradient-to-br from-secondary-50 to-primary-50 flex items-center justify-center p-4">
          <div className="max-w-md w-full">
            <div className="card border-danger-200 bg-danger-50">
              <div className="text-center">
                <div className="text-danger-600 text-6xl mb-4">
                  <AlertTriangle className="h-16 w-16 mx-auto" />
                </div>
                <h2 className="text-2xl font-bold text-danger-800 mb-2">
                  Something went wrong
                </h2>
                <p className="text-danger-700 mb-6">
                  An unexpected error occurred. Please try refreshing the page or starting a new game.
                </p>
                {this.state.error && (
                  <details className="text-left mb-6">
                    <summary className="cursor-pointer text-danger-600 font-medium">
                      Error Details
                    </summary>
                    <pre className="mt-2 text-xs text-danger-600 bg-danger-100 p-2 rounded overflow-auto">
                      {this.state.error.message}
                    </pre>
                  </details>
                )}
                <div className="space-x-4">
                  <button
                    onClick={() => window.location.reload()}
                    className="btn btn-primary flex items-center space-x-2"
                  >
                    <RotateCcw className="h-4 w-4" />
                    <span>Refresh Page</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
