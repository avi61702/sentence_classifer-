"""
Download additional NLTK resources needed for the classifier
"""

import nltk

def download_nltk_resources():
    print("Downloading required NLTK resources...")
    
    resources = [
        'punkt',
        'averaged_perceptron_tagger',
        'averaged_perceptron_tagger_eng',  # This is the missing one
        'stopwords',
        'wordnet',
        'omw-1.4'
    ]
    
    for resource in resources:
        try:
            print(f"Downloading {resource}...")
            nltk.download(resource)
            print(f"✅ {resource} downloaded successfully")
        except Exception as e:
            print(f"⚠️ Failed to download {resource}: {e}")

if __name__ == "__main__":
    download_nltk_resources()
    print("🎉 NLTK resource download completed!")
