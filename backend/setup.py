"""
Setup script for the Sentence Classification Backend
Installs dependencies and downloads required NLP models.
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n{description}...")
    print(f"Running: {command}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed:")
        print(f"Error: {e.stderr}")
        return False

def main():
    """Main setup function."""
    print("="*60)
    print("SENTENCE CLASSIFICATION BACKEND SETUP")
    print("="*60)
    
    # Get Python executable path
    python_exe = sys.executable
    
    # Install Python packages
    success = run_command(
        f'"{python_exe}" -m pip install -r requirements.txt',
        "Installing Python dependencies"
    )
    
    if not success:
        print("Failed to install dependencies. Please check the error messages above.")
        return False
    
    # Download spaCy English model
    success = run_command(
        f'"{python_exe}" -m spacy download en_core_web_sm',
        "Downloading spaCy English model"
    )
    
    if not success:
        print("Warning: spaCy model download failed. The classifier will work with reduced functionality.")
    
    # Download NLTK data
    print("\nDownloading NLTK data...")
    try:
        import nltk
        nltk.download('punkt')
        nltk.download('averaged_perceptron_tagger')
        nltk.download('stopwords')
        nltk.download('wordnet')
        print("✓ NLTK data downloaded successfully")
    except Exception as e:
        print(f"✗ NLTK data download failed: {str(e)}")
    
    print("\n" + "="*60)
    print("SETUP COMPLETED!")
    print("="*60)
    print("You can now run the application with:")
    print(f'  {python_exe} app.py')
    print("\nOr test the classifier with:")
    print(f'  {python_exe} sentence_classifier.py')
    print("="*60)

if __name__ == "__main__":
    main()
