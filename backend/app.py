"""
Flask API Server for Sentence Classification
Provides REST endpoints for the React frontend to interact with the classifier.
"""

import os
import sys
import shutil

def find_and_configure_ffmpeg():
    """Find and configure FFmpeg paths before pydub imports."""
    
    # Check if ffmpeg is in system PATH
    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")
    
    if ffmpeg_path and ffprobe_path:
        print("✅ FFmpeg found in system PATH")
        print(f"   ffmpeg: {ffmpeg_path}")
        print(f"   ffprobe: {ffprobe_path}")
        os.environ["FFMPEG_BINARY"] = ffmpeg_path
        os.environ["FFPROBE_BINARY"] = ffprobe_path
        return True
    
    # Try common Windows installation paths
    common_paths = [
        r"C:\ffmpeg\bin",
        r"C:\Program Files\ffmpeg\bin",
        r"C:\Program Files (x86)\ffmpeg\bin",
        os.path.join(os.environ.get('LOCALAPPDATA', ''), 'ffmpeg', 'bin'),
        os.path.join(os.environ.get('APPDATA', ''), 'ffmpeg', 'bin'),
    ]
    
    for base_path in common_paths:
        ffmpeg_exe = os.path.join(base_path, "ffmpeg.exe")
        ffprobe_exe = os.path.join(base_path, "ffprobe.exe")
        
        if os.path.isfile(ffmpeg_exe) and os.path.isfile(ffprobe_exe):
            print(f"✅ FFmpeg found at: {base_path}")
            print(f"   ffmpeg: {ffmpeg_exe}")
            print(f"   ffprobe: {ffprobe_exe}")
            
            # Set environment variables
            os.environ["FFMPEG_BINARY"] = ffmpeg_exe
            os.environ["FFPROBE_BINARY"] = ffprobe_exe
            
            # Also add to PATH for pydub
            if base_path not in os.environ.get("PATH", ""):
                os.environ["PATH"] = base_path + os.pathsep + os.environ.get("PATH", "")
            
            return True

    return False

# Configure FFmpeg FIRST
ffmpeg_configured = find_and_configure_ffmpeg()

# NOW import pydub (after FFmpeg is configured)
from flask import Flask, request, jsonify
from flask_cors import CORS
import speech_recognition as sr
import tempfile
from sentence_classifier import SentenceClassifier
import logging
from pydub import AudioSegment
import re

# Apply the configuration to AudioSegment
if ffmpeg_configured:
    if "FFMPEG_BINARY" in os.environ:
        AudioSegment.converter = os.environ["FFMPEG_BINARY"]
        AudioSegment.ffmpeg = os.environ["FFMPEG_BINARY"]
    if "FFPROBE_BINARY" in os.environ:
        AudioSegment.ffprobe = os.environ["FFPROBE_BINARY"]

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app, resources={
    r"/*": {
        "origins": "*",
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"]
    }
})

# Initialize the classifier
try:
    classifier = SentenceClassifier()
    logger.info("✅ Sentence classifier initialized successfully")
except Exception as e:
    logger.error(f"❌ Failed to initialize classifier: {e}")
    classifier = None

@app.route('/', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'message': 'Sentence Classification API is running',
        'version': '1.0.0',
        'ffmpeg_available': ffmpeg_configured,
        'classifier_loaded': classifier is not None
    })

@app.route('/classify', methods=['POST'])
def classify_sentences():
    """
    Classify sentences endpoint.
    Expects JSON with 'sentences' array or single 'sentence' string.
    """
    if classifier is None:
        return jsonify({'error': 'Classifier not initialized'}), 503
    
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
        
        logger.info(f"✅ Classified {len(sentences)} sentences successfully")
        
        return jsonify({
            'success': True,
            'results': results,
            'total_sentences': len(sentences)
        })
        
    except Exception as e:
        logger.error(f"❌ Error in classify_sentences: {str(e)}")
        return jsonify({'error': f'Classification failed: {str(e)}'}), 500

@app.route('/classify-voice', methods=['POST'])
def classify_voice():
    """
    Classify sentences from voice input.
    Expects audio file in the request.
    """
    if classifier is None:
        return jsonify({'error': 'Classifier not initialized'}), 503
    
    if not ffmpeg_configured:
        return jsonify({
            'error': 'FFmpeg is not configured. Voice recognition is unavailable.',
            'help': 'Please install FFmpeg and ensure it is in your system PATH or located at C:\\ffmpeg\\bin'
        }), 503
    
    temp_files = []
    
    try:
        # Check if audio file is present
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        
        if audio_file.filename == '':
            return jsonify({'error': 'No audio file selected'}), 400
        
        logger.info(f"📥 Received audio file: {audio_file.filename}")
        
        # Determine file extension
        file_ext = os.path.splitext(audio_file.filename)[1] or '.webm'
        
        # Create temporary file for the uploaded audio
        temp_input = tempfile.NamedTemporaryFile(delete=False, suffix=file_ext)
        temp_files.append(temp_input.name)
        audio_file.save(temp_input.name)
        temp_input.close()
        
        logger.info(f"💾 Saved temporary file: {temp_input.name}")
        
        # Create temporary WAV file
        temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
        wav_path = temp_wav.name
        temp_wav.close()
        temp_files.append(wav_path)
        
        try:
            logger.info(f"🔄 Converting audio to WAV format...")
            logger.info(f"   Using FFmpeg: {AudioSegment.ffmpeg}")
            logger.info(f"   Using FFprobe: {AudioSegment.ffprobe}")
            
            # Load and convert audio
            sound = AudioSegment.from_file(temp_input.name)
            sound.export(wav_path, format="wav")
            
            logger.info(f"✅ Audio conversion successful")
            
        except FileNotFoundError as e:
            logger.error(f"❌ FFmpeg executable not found: {e}")
            return jsonify({
                'error': 'FFmpeg executable not found',
                'details': str(e),
                'help': 'Ensure FFmpeg is installed and accessible'
            }), 500
            
        except Exception as e:
            logger.error(f"❌ Audio conversion failed: {str(e)}")
            return jsonify({
                'error': 'Audio conversion failed',
                'details': str(e),
                'help': 'The audio format may not be supported'
            }), 400
        
        try:
            # Initialize speech recognition
            recognizer = sr.Recognizer()
            
            logger.info("🎤 Performing speech recognition...")
            
            # Convert audio to text
            with sr.AudioFile(wav_path) as source:
                # Adjust for ambient noise
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio_data = recognizer.record(source)
                text = recognizer.recognize_google(audio_data)
            
            logger.info(f"✅ Transcription: '{text}'")
            
            # Split text into sentences
            sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
            
            if not sentences:
                return jsonify({
                    'error': 'No valid sentences found in audio',
                    'transcribed_text': text
                }), 400
            
            # Classify the sentences
            results = classifier.classify_sentences(sentences)
            
            logger.info(f"✅ Classified {len(sentences)} sentences from voice input")
            
            return jsonify({
                'success': True,
                'transcribed_text': text,
                'sentences': sentences,
                'results': results,
                'total_sentences': len(sentences)
            })
            
        except sr.UnknownValueError:
            logger.warning("⚠️ Speech recognition could not understand audio")
            return jsonify({
                'error': 'Could not understand the audio',
                'help': 'Please speak clearly and ensure good audio quality'
            }), 400
            
        except sr.RequestError as e:
            logger.error(f"❌ Speech recognition service error: {str(e)}")
            return jsonify({
                'error': 'Speech recognition service error',
                'details': str(e)
            }), 500
            
    except Exception as e:
        logger.error(f"❌ Error in classify_voice: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Voice classification failed',
            'details': str(e)
        }), 500
        
    finally:
        # Clean up all temporary files
        for temp_file in temp_files:
            try:
                if os.path.exists(temp_file):
                    os.unlink(temp_file)
                    logger.debug(f"🗑️ Cleaned up: {temp_file}")
            except Exception as e:
                logger.warning(f"⚠️ Could not delete temporary file {temp_file}: {e}")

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
            "Practice makes perfect."
        ],
        'non_common_sentences': [
            "I met Riya in Delhi last week.",
            "My flight was delayed.",
            "I love mangoes more than apples.",
            "John visited Paris in 2023.",
            "We had dinner at that new restaurant.",
            "She completed her project yesterday.",
            "I think this movie is boring.",
            "Our team won the championship last year."
        ]
    }
    
    return jsonify(examples)

@app.route('/batch-classify', methods=['POST'])
def batch_classify():
    """
    Batch classify multiple sets of sentences.
    Useful for processing large amounts of text.
    """
    if classifier is None:
        return jsonify({'error': 'Classifier not initialized'}), 503
    
    try:
        data = request.get_json()
        
        if not data or 'batches' not in data:
            return jsonify({'error': 'No batches provided'}), 400
        
        batches = data['batches']
        all_results = []
        
        for batch_idx, batch in enumerate(batches):
            if 'sentences' not in batch:
                continue
                
            results = classifier.classify_sentences(batch['sentences'])
            batch_result = {
                'batch_id': batch_idx,
                'batch_name': batch.get('name', f'Batch {batch_idx + 1}'),
                'results': results,
                'total_sentences': len(results)
            }
            all_results.append(batch_result)
        
        logger.info(f"✅ Batch classified {len(all_results)} batches")
        
        return jsonify({
            'success': True,
            'batches': all_results,
            'total_batches': len(all_results)
        })
        
    except Exception as e:
        logger.error(f"❌ Error in batch_classify: {str(e)}")
        return jsonify({'error': f'Batch classification failed: {str(e)}'}), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {error}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    
    app.run(debug=True, host='0.0.0.0', port=5000)