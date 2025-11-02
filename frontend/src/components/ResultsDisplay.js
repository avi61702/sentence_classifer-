import React from 'react';
import './ResultsDisplay.css';

const ResultsDisplay = ({ results }) => {
  if (!results || results.length === 0) {
    return null;
  }

  const commonCount = results.filter(r => r.classification === 'Common').length;
  const nonCommonCount = results.length - commonCount;
  const avgConfidence = results.reduce((sum, r) => sum + r.confidence, 0) / results.length;

  const getClassificationIcon = (classification) => {
    return classification === 'Common' ? '🌍' : '👤';
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'high';
    if (confidence >= 0.6) return 'medium';
    return 'low';
  };

  const getConfidenceLabel = (confidence) => {
    if (confidence >= 0.8) return 'High';
    if (confidence >= 0.6) return 'Medium';
    return 'Low';
  };

  return (
    <div className="results-display">
      {/* Summary Statistics */}
      <div className="results-summary">
        <div className="summary-card">
          <h4>📊 Summary</h4>
          <div className="summary-stats">
            <div className="stat">
              <span className="stat-value">{results.length}</span>
              <span className="stat-label">Total Sentences</span>
            </div>
            <div className="stat common">
              <span className="stat-value">{commonCount}</span>
              <span className="stat-label">Common</span>
            </div>
            <div className="stat non-common">
              <span className="stat-value">{nonCommonCount}</span>
              <span className="stat-label">Non-Common</span>
            </div>
            <div className="stat">
              <span className="stat-value">{(avgConfidence * 100).toFixed(1)}%</span>
              <span className="stat-label">Avg Confidence</span>
            </div>
          </div>
        </div>
      </div>

      {/* Individual Results */}
      <div className="results-list">
        {results.map((result, index) => (
          <div 
            key={result.id || index} 
            className={`result-card ${result.classification.toLowerCase()}`}
          >
            <div className="result-header">
              <div className="classification-badge">
                <span className="classification-icon">
                  {getClassificationIcon(result.classification)}
                </span>
                <span className="classification-text">
                  {result.classification}
                </span>
              </div>
              
              <div className={`confidence-badge ${getConfidenceColor(result.confidence)}`}>
                <span className="confidence-text">
                  {getConfidenceLabel(result.confidence)} ({(result.confidence * 100).toFixed(1)}%)
                </span>
              </div>
            </div>

            <div className="sentence-text">
              "{result.sentence}"
            </div>

            <div className="explanation">
              <strong>Why:</strong> {result.explanation}
            </div>

            {result.features && (
              <div className="features">
                <h5>🔍 Analysis Details:</h5>
                <div className="features-grid">
                  {Object.entries(result.features).map(([feature, value]) => (
                    <div 
                      key={feature} 
                      className={`feature-item ${value ? 'feature-present' : 'feature-absent'}`}
                    >
                      <span className="feature-indicator">
                        {value ? '✓' : '×'}
                      </span>
                      <span className="feature-name">
                        {formatFeatureName(feature)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

// Helper function to format feature names for display
const formatFeatureName = (featureName) => {
  const nameMap = {
    'has_personal_pronouns': 'Personal Pronouns',
    'has_past_tense': 'Past Tense',
    'has_specific_entities': 'Specific Entities',
    'has_universal_patterns': 'Universal Patterns',
    'has_preferences': 'Personal Preferences'
  };
  
  return nameMap[featureName] || featureName.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
};

export default ResultsDisplay;
