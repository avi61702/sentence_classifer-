# 🤖 Sentence Classification System

A comprehensive AI-powered system that classifies sentences into **Common** (universal/general) and **Non-Common** (specific/personal) categories. Built with Python backend and React frontend, featuring text input, voice recognition, and detailed analysis.

## 📋 Table of Contents

- [Features](#-features)
- [Classification Rules](#-classification-rules)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Project Structure](#-project-structure)
- [Examples](#-examples)
- [Development](#-development)
- [Contributing](#-contributing)

## 🚀 Features

### Core Functionality
- **Rule-based NLP Classification**: Uses NLTK and spaCy for advanced text analysis
- **Text Input**: Type or paste sentences for classification
- **Voice Input**: Record speech that's automatically transcribed and classified
- **Batch Processing**: Classify multiple sentences simultaneously
- **Detailed Analysis**: Get explanations and confidence scores for each classification

### Frontend Features
- **Modern React Interface**: Clean, responsive design
- **Real-time Classification**: Instant results with loading indicators
- **Interactive Examples**: Pre-loaded examples to test the system
- **Voice Recording**: Browser-based audio capture and processing
- **Results Visualization**: Color-coded results with detailed breakdowns

### Backend Features
- **RESTful API**: Well-documented endpoints for all operations
- **NLP Processing**: Advanced linguistic analysis using multiple features
- **Error Handling**: Comprehensive error messages and validation
- **Extensible Architecture**: Easy to add new classification rules

## 📖 Classification Rules

### Common Sentences ✅
- **Universal truths or facts** (e.g., "Water boils at 100°C")
- **General advice or wisdom** (e.g., "Practice makes perfect")
- **Broadly applicable statements** (e.g., "Education is important")
- Often use present/future tense
- Contain universal quantifiers (always, everyone, all)

### Non-Common Sentences ❌
- **Personal experiences** (e.g., "I went to Paris last week")
- **Specific names, dates, places** (e.g., "John graduated in 2020")
- **Personal opinions/preferences** (e.g., "I love chocolate")
- **Context-dependent statements** (e.g., "My flight was delayed")
- Often use past tense or personal pronouns

## 🏗️ Architecture

```
Classification System
│
├── Backend (Python Flask)
│   ├── NLP Processing (NLTK, spaCy)
│   ├── Classification Engine
│   ├── Voice Recognition
│   └── REST API
│
└── Frontend (React)
    ├── Text Input Interface
    ├── Voice Recording
    ├── Results Display
    └── Example Gallery
```

## 💻 Installation

### Prerequisites
- Python 3.8+ (3.13.7 recommended)
- Node.js 16+ and npm
- Modern web browser with microphone support (for voice features)

### Backend Setup

1. **Clone and navigate to the project:**
```powershell
cd e:\classificationProject\backend
```

2. **Create and activate virtual environment:**
```powershell
python -m venv .venv
.venv\Scripts\activate
```

3. **Install dependencies and setup:**
```powershell
pip install -r requirements.txt
python setup.py
```

4. **Test the classifier:**
```powershell
python sentence_classifier.py
```

5. **Start the API server:**
```powershell
python app.py
```

The server will start on `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend directory:**
```powershell
cd e:\classificationProject\frontend
```

2. **Install dependencies:**
```powershell
npm install
```

3. **Start the development server:**
```powershell
npm start
```

The frontend will open at `http://localhost:3000`

## 🎯 Usage

### Web Interface

1. **Open your browser** to `http://localhost:3000`
2. **Choose input method:**
   - **📝 Text Input**: Type or paste sentences
   - **🎤 Voice Input**: Record speech for transcription and classification
   - **📚 Examples**: Try pre-loaded examples

3. **View results** with explanations, confidence scores, and feature analysis

### Command Line

```python
from sentence_classifier import SentenceClassifier

# Initialize classifier
classifier = SentenceClassifier()

# Classify single sentence
result = classifier.classify_single_sentence("Time waits for no one.")
print(f"Classification: {result[0]}")
print(f"Confidence: {result[2]:.3f}")

# Classify multiple sentences
sentences = ["Water is essential.", "I love pizza."]
results = classifier.classify_sentences(sentences)
for result in results:
    print(f"{result['sentence']} → {result['classification']}")
```

### Voice Input

1. Click **🎤 Voice Input** tab
2. Click **Start Recording** (allow microphone access)
3. Speak clearly with pauses between sentences
4. Click **Stop Recording**
5. Click **Transcribe & Classify** to process

## 📚 API Documentation

### Base URL: `http://localhost:5000`

#### Health Check
```http
GET /
```
Returns server status and version information.

#### Classify Sentences
```http
POST /classify
Content-Type: application/json

{
  "sentences": ["Time waits for no one.", "I met John yesterday."]
}
```

#### Voice Classification
```http
POST /classify-voice
Content-Type: multipart/form-data

Form data:
- audio: audio file (WAV format)
```

#### Get Examples
```http
GET /examples
```
Returns example sentences for testing.

#### Batch Classification
```http
POST /batch-classify
Content-Type: application/json

{
  "batches": [
    {
      "name": "Test Batch",
      "sentences": ["sentence1", "sentence2"]
    }
  ]
}
```

## 📁 Project Structure

```
classificationProject/
│
├── backend/
│   ├── sentence_classifier.py    # Main classification engine
│   ├── app.py                   # Flask API server
│   ├── demo.py                  # Demonstration script
│   ├── test_api.py              # API testing suite
│   ├── setup.py                 # Setup and installation
│   └── requirements.txt         # Python dependencies
│
├── frontend/
│   ├── public/
│   │   ├── index.html          # HTML template
│   │   └── manifest.json       # PWA manifest
│   ├── src/
│   │   ├── components/
│   │   │   ├── SentenceInput.js    # Text input component
│   │   │   ├── VoiceInput.js       # Voice recording component
│   │   │   ├── ResultsDisplay.js   # Results visualization
│   │   │   └── ExamplesPanel.js    # Example sentences
│   │   ├── App.js              # Main application
│   │   ├── index.js            # React entry point
│   │   └── *.css              # Styling files
│   └── package.json            # Node.js dependencies
│
└── README.md                   # This file
```

## 🧪 Examples

### Common Sentences
- "Time waits for no one." → Common (0.892 confidence)
- "Water is essential for life." → Common (0.845 confidence)
- "Hard work always pays off." → Common (0.901 confidence)

### Non-Common Sentences  
- "I met Riya in Delhi last week." → Non-Common (0.934 confidence)
- "My favorite color is blue." → Non-Common (0.867 confidence)
- "We visited Paris in 2023." → Non-Common (0.923 confidence)

## 🔧 Development

### Running Tests

**Backend Tests:**
```powershell
cd backend
python demo.py                    # Run classification demo
python test_api.py                # Test API endpoints
```

**Frontend Tests:**
```powershell
cd frontend
npm test                          # Run React tests
```

### Adding New Features

1. **New Classification Rules**: Edit `sentence_classifier.py`
2. **API Endpoints**: Add to `app.py`
3. **Frontend Components**: Create in `src/components/`
4. **Styling**: Add CSS files for new components

### Configuration

- **Backend Port**: Change in `app.py` (default: 5000)
- **Frontend Port**: Change in `package.json` (default: 3000)
- **API URL**: Update in `App.js` if backend URL changes

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Test thoroughly
5. Commit changes (`git commit -m 'Add amazing feature'`)
6. Push to branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Development Guidelines

- Follow PEP 8 for Python code
- Use ESLint configuration for JavaScript
- Add comments for complex logic
- Include tests for new features
- Update documentation

## 📄 License

This project is licensed under the MIT License. See LICENSE file for details.

## 🙏 Acknowledgments

- **NLTK** for natural language processing tools
- **spaCy** for advanced NLP capabilities
- **Flask** for the web API framework
- **React** for the frontend framework
- **SpeechRecognition** for voice input processing

## 📞 Support

For questions, issues, or contributions:
- Create an issue in the repository
- Check the documentation
- Review the example code

---

**Made with ❤️ by Expert Python Developer**

*Classification System v1.0 - September 2025*
