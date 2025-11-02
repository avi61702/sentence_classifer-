import React, { useState } from 'react';
import './ExamplesPanel.css';

const ExamplesPanel = ({ examples, onClassify, loading }) => {
  const [selectedExamples, setSelectedExamples] = useState([]);

  const toggleExample = (sentence) => {
    setSelectedExamples(prev => {
      if (prev.includes(sentence)) {
        return prev.filter(s => s !== sentence);
      } else {
        return [...prev, sentence];
      }
    });
  };

  const selectAllCommon = () => {
    setSelectedExamples(examples.common_sentences);
  };

  const selectAllNonCommon = () => {
    setSelectedExamples(examples.non_common_sentences);
  };

  const selectAll = () => {
    setSelectedExamples([...examples.common_sentences, ...examples.non_common_sentences]);
  };

  const clearSelection = () => {
    setSelectedExamples([]);
  };

  const handleClassify = () => {
    if (selectedExamples.length > 0) {
      onClassify(selectedExamples);
    }
  };

  const isSelected = (sentence) => selectedExamples.includes(sentence);

  return (
    <div className="examples-panel">
      <div className="examples-header">
        <h3>📚 Example Sentences</h3>
        <p>Select example sentences to see how the classifier works:</p>
      </div>

      <div className="selection-controls">
        <button 
          onClick={selectAllCommon} 
          className="control-btn common"
          disabled={loading}
        >
          Select All Common
        </button>
        <button 
          onClick={selectAllNonCommon} 
          className="control-btn non-common"
          disabled={loading}
        >
          Select All Non-Common
        </button>
        <button 
          onClick={selectAll} 
          className="control-btn all"
          disabled={loading}
        >
          Select All
        </button>
        <button 
          onClick={clearSelection} 
          className="control-btn clear"
          disabled={loading}
        >
          Clear Selection
        </button>
      </div>

      <div className="examples-content">
        <div className="examples-section common-section">
          <h4>🌍 Common Sentences (Universal/General)</h4>
          <p className="section-description">
            These sentences express universal truths, general advice, or broadly applicable statements.
          </p>
          
          <div className="examples-list">
            {examples.common_sentences.map((sentence, index) => (
              <div 
                key={index} 
                className={`example-item common ${isSelected(sentence) ? 'selected' : ''}`}
                onClick={() => toggleExample(sentence)}
              >
                <div className="example-checkbox">
                  <input 
                    type="checkbox" 
                    checked={isSelected(sentence)}
                    onChange={() => toggleExample(sentence)}
                    disabled={loading}
                  />
                </div>
                <div className="example-text">
                  "{sentence}"
                </div>
                <div className="example-icon">
                  🌍
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="examples-section non-common-section">
          <h4>👤 Non-Common Sentences (Specific/Personal)</h4>
          <p className="section-description">
            These sentences are personal, specific to individuals, or context-dependent.
          </p>
          
          <div className="examples-list">
            {examples.non_common_sentences.map((sentence, index) => (
              <div 
                key={index} 
                className={`example-item non-common ${isSelected(sentence) ? 'selected' : ''}`}
                onClick={() => toggleExample(sentence)}
              >
                <div className="example-checkbox">
                  <input 
                    type="checkbox" 
                    checked={isSelected(sentence)}
                    onChange={() => toggleExample(sentence)}
                    disabled={loading}
                  />
                </div>
                <div className="example-text">
                  "{sentence}"
                </div>
                <div className="example-icon">
                  👤
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {selectedExamples.length > 0 && (
        <div className="classify-section">
          <div className="selected-count">
            <span>{selectedExamples.length} sentence{selectedExamples.length !== 1 ? 's' : ''} selected</span>
          </div>
          <button 
            onClick={handleClassify}
            className="classify-btn"
            disabled={loading}
          >
            {loading ? 'Classifying...' : `Classify Selected (${selectedExamples.length})`}
          </button>
        </div>
      )}

      <div className="examples-explanation">
        <h4>🔍 Understanding the Classification</h4>
        <div className="explanation-grid">
          <div className="explanation-card common">
            <h5>🌍 Common Sentences</h5>
            <ul>
              <li>Universal truths or facts</li>
              <li>General advice or wisdom</li>
              <li>Statements applicable to everyone</li>
              <li>Often use present or future tense</li>
              <li>Contain words like "always", "everyone", "should"</li>
            </ul>
          </div>
          <div className="explanation-card non-common">
            <h5>👤 Non-Common Sentences</h5>
            <ul>
              <li>Personal experiences or opinions</li>
              <li>Specific names, dates, or places</li>
              <li>Context-dependent statements</li>
              <li>Often use past tense</li>
              <li>Contain personal pronouns (I, we, my, etc.)</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ExamplesPanel;
