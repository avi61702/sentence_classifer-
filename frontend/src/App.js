import React, { useState, useEffect } from 'react';
import axios from 'axios';
import SentenceInput from './components/SentenceInput';
import VoiceInput from './components/VoiceInput';
import ResultsDisplay from './components/ResultsDisplay';
import ExamplesPanel from './components/ExamplesPanel';
import './App.css';

const API_BASE_URL = 'http://localhost:5000';

function App() {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('text');
  const [examples, setExamples] = useState(null);

  useEffect(() => {
    // Load examples on component mount
    loadExamples();
  }, []);

  const loadExamples = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/examples`);
      setExamples(response.data);
    } catch (err) {
      console.error('Failed to load examples:', err);
    }
  };

  const classifyText = async (sentences) => {
    setLoading(true);
    setError('');
    
    try {
      const response = await axios.post(`${API_BASE_URL}/classify`, {
        sentences: Array.isArray(sentences) ? sentences : [sentences]
      });
      
      if (response.data.success) {
        setResults(response.data.results);
      } else {
        setError('Classification failed');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to classify sentences');
      console.error('Classification error:', err);
    } finally {
      setLoading(false);
    }
  };

  const classifyVoice = async (audioBlob) => {
    setLoading(true);
    setError('');

    console.log('Classifying voice input...');
    
    try {
      const formData = new FormData();
      // formData.append('audio', audioBlob, 'audio.wav');
      formData.append('audio', audioBlob, `recording.${audioBlob.type.split('/')[1] || 'webm'}`);

      
      const response = await axios.post(`${API_BASE_URL}/classify-voice`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      
      if (response.data.success) {
        setResults(response.data.results);
      } else {
        setError('Voice classification failed');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to process voice input');
      console.error('Voice classification error:', err);
    } finally {
      setLoading(false);
    }
  };

  const clearResults = () => {
    setResults([]);
    setError('');
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🤖 Sentence Classifier</h1>
        <p>Classify sentences as Common (universal) or Non-Common (specific/personal)</p>
      </header>

      <main className="App-main">
        <div className="tabs">
          <button 
            className={`tab ${activeTab === 'text' ? 'active' : ''}`}
            onClick={() => setActiveTab('text')}
          >
            📝 Text Input
          </button>
          <button 
            className={`tab ${activeTab === 'voice' ? 'active' : ''}`}
            onClick={() => setActiveTab('voice')}
          >
            🎤 Voice Input
          </button>
          <button 
            className={`tab ${activeTab === 'examples' ? 'active' : ''}`}
            onClick={() => setActiveTab('examples')}
          >
            📚 Examples
          </button>
        </div>

        <div className="tab-content">
          {activeTab === 'text' && (
            <SentenceInput 
              onClassify={classifyText}
              loading={loading}
            />
          )}
          
          {activeTab === 'voice' && (
            <VoiceInput 
              onClassify={classifyVoice}
              loading={loading}
            />
          )}
          
          {activeTab === 'examples' && examples && (
            <ExamplesPanel 
              examples={examples}
              onClassify={classifyText}
              loading={loading}
            />
          )}
        </div>

        {error && (
          <div className="error-message">
            <span>❌ {error}</span>
            <button onClick={() => setError('')} className="close-btn">×</button>
          </div>
        )}

        {results.length > 0 && (
          <>
            <div className="results-header">
              <h2>Classification Results</h2>
              <button onClick={clearResults} className="clear-btn">
                Clear Results
              </button>
            </div>
            <ResultsDisplay results={results} />
          </>
        )}

        {loading && (
          <div className="loading">
            <div className="spinner"></div>
            <p>Classifying sentences...</p>
          </div>
        )}
      </main>

      <footer className="App-footer">
        <p>
          Built with React + Python Flask | 
          <a href="#about" onClick={(e) => {
            e.preventDefault();
            alert('Sentence Classification System v1.0\n\nClassifies sentences into:\n• Common: Universal facts, advice, general statements\n• Non-Common: Personal, specific, context-dependent statements\n\nFeatures:\n• Text input classification\n• Voice input support\n• Detailed explanations\n• Confidence scoring');
          }}> About</a>
        </p>
      </footer>
    </div>
  );
}

export default App;
