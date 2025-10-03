import React, { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';

interface ExpandableTextProps {
  text: string;
  maxLength?: number;
  className?: string;
  expandButtonClassName?: string;
}

export const ExpandableText: React.FC<ExpandableTextProps> = ({
  text,
  maxLength = 100,
  className = '',
  expandButtonClassName = ''
}) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const needsTruncation = text.length > maxLength;

  const displayText = needsTruncation && !isExpanded
    ? text.slice(0, maxLength) + '...'
    : text;

  if (!needsTruncation) {
    return <span className={className}>{text}</span>;
  }

  return (
    <div className="group">
      <span className={className}>{displayText}</span>
      {needsTruncation && (
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className={`inline-flex items-center ml-1 text-xs text-primary-600 hover:text-primary-800 transition-colors ${expandButtonClassName}`}
          type="button"
        >
          {isExpanded ? (
            <>
              <ChevronUp className="h-3 w-3 mr-1" />
              Less
            </>
          ) : (
            <>
              <ChevronDown className="h-3 w-3 mr-1" />
              More
            </>
          )}
        </button>
      )}
    </div>
  );
};