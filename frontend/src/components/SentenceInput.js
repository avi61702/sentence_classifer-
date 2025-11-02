import React, { useState } from 'react';
import './SentenceInput.css';

const SentenceInput = ({ onClassify, loading }) => {
  const [input, setInput] = useState('');
  const [sentences, setSentences] = useState([]);

  const handleInputChange = (e) => {
    setInput(e.target.value);
  };

  const addSentence = () => {
    if (input.trim()) {
      setSentences([...sentences, input.trim()]);
      setInput('');
    }
  };

  const removeSentence = (index) => {
    setSentences(sentences.filter((_, i) => i !== index));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    // Add current input if not empty
    let allSentences = [...sentences];
    if (input.trim()) {
      allSentences.push(input.trim());
    }
    
    if (allSentences.length > 0) {
      onClassify(allSentences);
    }
  };

  const handleBulkInput = (e) => {
    const text = e.target.value;
    // Split by common sentence endings and filter empty strings
    const parsedSentences = text
      .split(/[.!?]+/)
      .map(s => s.trim())
      .filter(s => s.length > 0);
    
    setSentences(parsedSentences);
    setInput('');
  };

  const clearAll = () => {
    setSentences([]);
    setInput('');
  };

  return (
    <div className="sentence-input">
      <div className="input-section">
        <h3>📝 Enter Sentences to Classify</h3>
        
        <div className="input-methods">
          <div className="single-input">
            <label htmlFor="sentence-input">Add one sentence at a time:</label>
            <div className="input-group">
              <input
                id="sentence-input"
                type="text"
                value={input}
                onChange={handleInputChange}
                placeholder="Enter a sentence..."
                onKeyPress={(e) => e.key === 'Enter' && addSentence()}
                disabled={loading}
              />
              <button 
                type="button" 
                onClick={addSentence}
                disabled={!input.trim() || loading}
                className="add-btn"
              >
                Add
              </button>
            </div>
          </div>

          <div className="bulk-input">
            <label htmlFor="bulk-input">Or paste multiple sentences:</label>
            <textarea
              id="bulk-input"
              placeholder="Paste multiple sentences here. They will be automatically separated by punctuation (. ! ?)..."
              onChange={handleBulkInput}
              disabled={loading}
              rows={4}
            />
          </div>
        </div>
      </div>

      {sentences.length > 0 && (
        <div className="sentences-list">
          <div className="list-header">
            <h4>Sentences to classify ({sentences.length}):</h4>
            <button onClick={clearAll} className="clear-all-btn" disabled={loading}>
              Clear All
            </button>
          </div>
          
          <ul className="sentences">
            {sentences.map((sentence, index) => (
              <li key={index} className="sentence-item">
                <span className="sentence-text">{sentence}</span>
                <button 
                  onClick={() => removeSentence(index)}
                  className="remove-btn"
                  disabled={loading}
                  title="Remove sentence"
                >
                  ×
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      <form onSubmit={handleSubmit} className="submit-form">
        <button 
          type="submit" 
          disabled={loading || (sentences.length === 0 && !input.trim())}
          className="classify-btn"
        >
          {loading ? 'Classifying...' : `Classify ${sentences.length + (input.trim() ? 1 : 0)} Sentence${sentences.length + (input.trim() ? 1 : 0) !== 1 ? 's' : ''}`}
        </button>
      </form>

      <div className="examples-hint">
        <p>💡 <strong>Examples:</strong></p>
        <ul>
          <li><strong>Common:</strong> "Time waits for no one." (universal truth)</li>
          <li><strong>Non-Common:</strong> "I met John yesterday." (personal, specific)</li>
        </ul>
      </div>
    </div>
  );
};

export default SentenceInput;
