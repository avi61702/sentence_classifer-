import React, { useState, useRef } from 'react';
import './VoiceInput.css';

const VoiceInput = ({ onClassify, loading }) => {
  const [isRecording, setIsRecording] = useState(false);
  const [audioBlob, setAudioBlob] = useState(null);
  const [transcribedText, setTranscribedText] = useState('');
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      console.log('MediaRecorder format:', mediaRecorder.mimeType); 
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.addEventListener('dataavailable', (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      });

      // mediaRecorder.addEventListener('stop', () => {
      //   const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
      //   setAudioBlob(audioBlob);
      //   stream.getTracks().forEach(track => track.stop());
      // });

      mediaRecorder.addEventListener('stop', () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: mediaRecorder.mimeType });
        console.log('Actual Blob type:', audioBlob.type);
        audioBlob.arrayBuffer().then(buffer => {
          const header = new Uint8Array(buffer.slice(0, 16));
          console.log('Header bytes:', header);
        });
        setAudioBlob(audioBlob);
        stream.getTracks().forEach(track => track.stop());
      });

      mediaRecorder.start();
      setIsRecording(true);
    } catch (error) {
      console.error('Error starting recording:', error);
      alert('Could not access microphone. Please check permissions.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  const handleClassify = () => {
    if (audioBlob) {
      onClassify(audioBlob);
    }
  };

  const clearRecording = () => {
    setAudioBlob(null);
    setTranscribedText('');
    audioChunksRef.current = [];
  };

  const playRecording = () => {
    if (audioBlob) {
      const audio = new Audio(URL.createObjectURL(audioBlob));
      audio.play();
    }
  };

  return (
    <div className="voice-input">
      <div className="voice-section">
        <h3>🎤 Voice Input Classification</h3>
        <p>Record your voice speaking sentences, and they'll be automatically transcribed and classified.</p>

        <div className="recording-controls">
          {!isRecording && !audioBlob && (
            <button 
              onClick={startRecording}
              className="record-btn start-record"
              disabled={loading}
            >
              <span className="btn-icon">🎤</span>
              Start Recording
            </button>
          )}

          {isRecording && (
            <button 
              onClick={stopRecording}
              className="record-btn stop-record"
            >
              <span className="btn-icon recording-pulse">⏹️</span>
              Stop Recording
            </button>
          )}

          {audioBlob && !isRecording && (
            <div className="recording-complete">
              <div className="audio-controls">
                <button 
                  onClick={playRecording}
                  className="control-btn"
                  title="Play recording"
                >
                  ▶️ Play
                </button>
                <button 
                  onClick={clearRecording}
                  className="control-btn"
                  disabled={loading}
                  title="Clear recording"
                >
                  🗑️ Clear
                </button>
              </div>
              
              <button 
                onClick={handleClassify}
                className="classify-btn"
                disabled={loading}
              >
                {loading ? 'Processing...' : '🔍 Transcribe & Classify'}
              </button>
            </div>
          )}
        </div>

        {isRecording && (
          <div className="recording-indicator">
            <div className="pulse-ring"></div>
            <div className="recording-text">Recording... Speak clearly</div>
          </div>
        )}

        {transcribedText && (
          <div className="transcription">
            <h4>Transcribed Text:</h4>
            <p className="transcribed-text">{transcribedText}</p>
          </div>
        )}
      </div>

      <div className="voice-instructions">
        <h4>📋 Instructions:</h4>
        <ol>
          <li>Click "Start Recording" and allow microphone access</li>
          <li>Speak clearly with sentences separated by pauses</li>
          <li>Click "Stop Recording" when finished</li>
          <li>Click "Transcribe & Classify" to process your speech</li>
        </ol>
        
        <div className="voice-examples">
          <p><strong>💡 Example phrases to try:</strong></p>
          <ul>
            <li>"Time waits for no one. I met Sarah yesterday."</li>
            <li>"Water is essential for life. My favorite color is blue."</li>
            <li>"Hard work pays off. We visited Paris last summer."</li>
          </ul>
        </div>
      </div>

      <div className="browser-support">
        <p>
          <strong>Note:</strong> Voice recording requires a modern browser with microphone support. 
          Please allow microphone access when prompted.
        </p>
      </div>
    </div>
  );
};

export default VoiceInput;
