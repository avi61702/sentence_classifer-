"""
Simplified Flask API Server for Sentence Classification
Uses the lightweight classifier without heavy dependencies.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import tempfile
import os
import logging

# Try to import speech recognition, but handle gracefully if not available
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    print("⚠️ Speech recognition not available. Voice features will be disabled.")

# Try to import the full classifier, fall back to simple one
try:
    from sentence_classifier import SentenceClassifier
    print("✅ Using full sentence classifier with spaCy support")
except ImportError:
    from simple_classifier import SimpleSentenceClassifier as SentenceClassifier
    print("✅ Using simplified sentence classifier")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Initialize the classifier
try:
    classifier = SentenceClassifier()
    logger.info("Sentence classifier initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize classifier: {e}")
    classifier = None

@app.route('/', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'message': 'Sentence Classification API is running',
        'version': '1.0.0',
        'features': {
            'text_classification': classifier is not None,
            'voice_recognition': SPEECH_RECOGNITION_AVAILABLE
        }
    })

@app.route('/classify', methods=['POST'])
def classify_sentences():
    """
    Classify sentences endpoint.
    Expects JSON with 'sentences' array or single 'sentence' string.
    """
    if classifier is None:
        return jsonify({'error': 'Classifier not available'}), 500
        
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        sentences = []
        
        # Handle both single sentence and multiple sentences
        if 'sentence' in data:
            sentences = [data['sentence']]
        elif 'sentences' in data:
            sentences = data['sentences']
        else:
            return jsonify({'error': 'No sentences provided. Use "sentence" or "sentences" field'}), 400
        
        # Validate sentences
        if not sentences or not all(isinstance(s, str) and s.strip() for s in sentences):
            return jsonify({'error': 'Invalid sentences provided'}), 400
        
        # Classify sentences
        results = classifier.classify_sentences(sentences)
        
        logger.info(f"Classified {len(sentences)} sentences successfully")
        
        return jsonify({
            'success': True,
            'results': results,
            'total_sentences': len(sentences)
        })
        
    except Exception as e:
        logger.error(f"Error in classify_sentences: {str(e)}")
        return jsonify({'error': f'Classification failed: {str(e)}'}), 500

@app.route('/classify-voice', methods=['POST'])
def classify_voice():
    """
    Classify sentences from voice input.
    Expects audio file in the request.
    """
    if not SPEECH_RECOGNITION_AVAILABLE:
        return jsonify({'error': 'Voice recognition not available. Please install SpeechRecognition and pyaudio.'}), 501
    
    if classifier is None:
        return jsonify({'error': 'Classifier not available'}), 500
        
    try:
        # Check if audio file is present
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        
        if audio_file.filename == '':
            return jsonify({'error': 'No audio file selected'}), 400
        
        # Create a temporary file to store the audio
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_audio:
            audio_file.save(temp_audio.name)
            temp_audio_path = temp_audio.name
        
        try:
            # Initialize speech recognition
            recognizer = sr.Recognizer()
            
            # Convert audio to text
            with sr.AudioFile(temp_audio_path) as source:
                # Adjust for ambient noise
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio_data = recognizer.record(source)
                text = recognizer.recognize_google(audio_data)
            
            logger.info(f"Voice recognition successful: {text}")
            
            # Split text into sentences
            import re
            sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
            
            if not sentences:
                return jsonify({'error': 'No valid sentences found in audio'}), 400
            
            # Classify the sentences
            results = classifier.classify_sentences(sentences)
            
            return jsonify({
                'success': True,
                'transcribed_text': text,
                'sentences': sentences,
                'results': results,
                'total_sentences': len(sentences)
            })
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
        
    except sr.UnknownValueError:
        logger.warning("Speech recognition could not understand audio")
        return jsonify({'error': 'Could not understand the audio. Please speak clearly and ensure good audio quality.'}), 400
    except sr.RequestError as e:
        logger.error(f"Speech recognition service error: {str(e)}")
        return jsonify({'error': f'Speech recognition service error: {str(e)}'}), 500
    except Exception as e:
        logger.error(f"Error in classify_voice: {str(e)}")
        return jsonify({'error': f'Voice classification failed: {str(e)}'}), 500

@app.route('/examples', methods=['GET'])
def get_examples():
    """Get example sentences for testing."""
    examples = {
        'common_sentences': [
            "Time waits for no one.",
            "Water is essential for life.",
            "Be kind to others.",
            "Hard work always pays off.",
            "Education is important for everyone.",
            "The sun rises in the east.",
            "Health is wealth.",
            "Practice makes perfect.",
            "Knowledge is power.",
            "Patience is a virtue."
        ],
        'non_common_sentences': [
            "I met Riya in Delhi last week.",
            "My flight was delayed.",
            "I love mangoes more than apples.",
            "John visited Paris in 2023.",
            "We had dinner at that new restaurant.",
            "She completed her project yesterday.",
            "I think this movie is boring.",
            "Our team won the championship last year.",
            "My favorite color is blue.",
            "I prefer working from home."
        ]
    }
    
    return jsonify(examples)

@app.route('/test-classifier', methods=['GET'])
def test_classifier():
    """Test the classifier with predefined examples."""
    if classifier is None:
        return jsonify({'error': 'Classifier not available'}), 500
        
    try:
        # Get examples
        examples_response = get_examples()
        examples = examples_response.get_json()
        
        # Test both categories
        common_results = classifier.classify_sentences(examples['common_sentences'])
        non_common_results = classifier.classify_sentences(examples['non_common_sentences'])
        
        # Calculate accuracy
        common_correct = sum(1 for r in common_results if r['classification'] == 'Common')
        non_common_correct = sum(1 for r in non_common_results if r['classification'] == 'Non-Common')
        
        total_correct = common_correct + non_common_correct
        total_sentences = len(common_results) + len(non_common_results)
        accuracy = total_correct / total_sentences
        
        return jsonify({
            'success': True,
            'test_results': {
                'common_sentences': {
                    'total': len(common_results),
                    'correct': common_correct,
                    'accuracy': common_correct / len(common_results),
                    'results': common_results
                },
                'non_common_sentences': {
                    'total': len(non_common_results),
                    'correct': non_common_correct,
                    'accuracy': non_common_correct / len(non_common_results),
                    'results': non_common_results
                },
                'overall': {
                    'total_sentences': total_sentences,
                    'total_correct': total_correct,
                    'overall_accuracy': accuracy
                }
            }
        })
        
    except Exception as e:
        logger.error(f"Error in test_classifier: {str(e)}")
        return jsonify({'error': f'Classifier test failed: {str(e)}'}), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("🚀 SENTENCE CLASSIFICATION API SERVER")
    print("=" * 50)
    print("Available endpoints:")
    print("  GET  /                - Health check")
    print("  POST /classify        - Classify text sentences")
    print("  POST /classify-voice  - Classify voice input")
    print("  GET  /examples        - Get example sentences")
    print("  GET  /test-classifier - Run classifier tests")
    print(f"\n🌐 Server starting on http://localhost:5000")
    
    if not SPEECH_RECOGNITION_AVAILABLE:
        print("⚠️  Voice features disabled (install SpeechRecognition + pyaudio to enable)")
    
    if classifier is None:
        print("❌ Classifier initialization failed - check dependencies")
    else:
        print("✅ Classifier ready")
    
    print("=" * 50)
    
    app.run(debug=True, host='127.0.0.1', port=5000)
