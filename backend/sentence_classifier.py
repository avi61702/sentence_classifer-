"""
Sentence Classification System
Classifies sentences into Common and Non-Common categories based on NLP rules.

Author: Expert Python Developer
Date: September 2025
"""

import re
import nltk
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import spacy
from typing import List, Dict, Tuple
import json

class SentenceClassifier:
    """
    A rule-based sentence classifier that categorizes sentences into:
    - Common: Universal facts, advice, general statements
    - Non-Common: Personal, specific, context-dependent statements
    """
    
    def __init__(self):
        """Initialize the classifier with required NLP resources."""
        self.setup_nltk()
        self.setup_spacy()
        self.lemmatizer = WordNetLemmatizer()
        
        # Define patterns and keywords for classification
        self.personal_pronouns = {
            'i', 'me', 'my', 'mine', 'myself', 'you', 'your', 'yours', 
            'yourself', 'he', 'him', 'his', 'himself', 'she', 'her', 
            'hers', 'herself', 'we', 'us', 'our', 'ours', 'ourselves'
        }
        
        # Past tense indicators
        self.past_indicators = {
            'was', 'were', 'had', 'did', 'went', 'came', 'saw', 'met', 
            'visited', 'traveled', 'yesterday', 'last', 'ago', 'earlier'
        }
        
        # Common universal statement patterns
        self.universal_patterns = [
            r'\b(always|never|everyone|all|every|most|generally|usually)\b',
            r'\b(should|must|ought to|need to)\b',
            r'\b(is|are) (important|essential|necessary|crucial)\b'
        ]
        
        # Specific context indicators
        self.specific_indicators = {
            'dates', 'places', 'names', 'personal_experiences', 'preferences'
        }

    def setup_nltk(self):
        """Download required NLTK data."""
        try:
            nltk.data.find('tokenizers/punkt')
            nltk.data.find('taggers/averaged_perceptron_tagger')
            nltk.data.find('corpora/stopwords')
            nltk.data.find('corpora/wordnet')
        except LookupError:
            nltk.download('punkt')
            nltk.download('averaged_perceptron_tagger')
            nltk.download('stopwords')
            nltk.download('wordnet')

    def setup_spacy(self):
        """Load spaCy model for advanced NLP processing."""
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("spaCy model 'en_core_web_sm' not found. Please install it using:")
            print("python -m spacy download en_core_web_sm")
            self.nlp = None

    def has_personal_pronouns(self, sentence: str) -> bool:
        """Check if sentence contains personal pronouns."""
        words = word_tokenize(sentence.lower())
        return any(word in self.personal_pronouns for word in words)

    def has_past_tense_indicators(self, sentence: str) -> bool:
        """Check if sentence contains past tense indicators."""
        words = word_tokenize(sentence.lower())
        pos_tags = pos_tag(words)
        
        # Check for past tense verbs (VBD) and past indicators
        has_past_verb = any(tag == 'VBD' for word, tag in pos_tags)
        has_past_indicator = any(word in self.past_indicators for word in words)
        
        return has_past_verb or has_past_indicator

    def has_specific_entities(self, sentence: str) -> bool:
        """Check if sentence contains specific named entities."""
        if self.nlp is None:
            return False
            
        doc = self.nlp(sentence)
        
        # Check for person names, places, dates, organizations
        entity_types = {'PERSON', 'GPE', 'DATE', 'TIME', 'ORG', 'MONEY'}
        return any(ent.label_ in entity_types for ent in doc.ents)

    def has_universal_patterns(self, sentence: str) -> bool:
        """Check if sentence matches universal statement patterns."""
        sentence_lower = sentence.lower()
        return any(re.search(pattern, sentence_lower) for pattern in self.universal_patterns)

    def has_preference_indicators(self, sentence: str) -> bool:
        """Check if sentence expresses personal preferences or opinions."""
        preference_words = {
            'love', 'hate', 'like', 'dislike', 'prefer', 'enjoy', 'favorite',
            'think', 'believe', 'feel', 'opinion', 'personally'
        }
        words = word_tokenize(sentence.lower())
        return any(word in preference_words for word in words)

    def analyze_sentence_structure(self, sentence: str) -> Dict[str, bool]:
        """Analyze various linguistic features of the sentence."""
        return {
            'has_personal_pronouns': self.has_personal_pronouns(sentence),
            'has_past_tense': self.has_past_tense_indicators(sentence),
            'has_specific_entities': self.has_specific_entities(sentence),
            'has_universal_patterns': self.has_universal_patterns(sentence),
            'has_preferences': self.has_preference_indicators(sentence)
        }

    def classify_single_sentence(self, sentence: str) -> Tuple[str, Dict[str, bool], float]:
        """
        Classify a single sentence as Common or Non-Common.
        
        Args:
            sentence (str): The sentence to classify
            
        Returns:
            Tuple[str, Dict[str, bool], float]: Classification, features, confidence
        """
        features = self.analyze_sentence_structure(sentence)
        
        # Scoring system for classification
        common_score = 0
        non_common_score = 0
        
        # Evidence for Non-Common sentences
        if features['has_personal_pronouns']:
            non_common_score += 2
        if features['has_past_tense']:
            non_common_score += 2
        if features['has_specific_entities']:
            non_common_score += 3
        if features['has_preferences']:
            non_common_score += 2
            
        # Evidence for Common sentences
        if features['has_universal_patterns']:
            common_score += 3
        if not features['has_personal_pronouns'] and not features['has_past_tense']:
            common_score += 1
            
        # Determine classification
        if non_common_score > common_score:
            classification = "Non-Common"
            confidence = min(non_common_score / (non_common_score + common_score + 1), 0.95)
        else:
            classification = "Common"
            confidence = min(common_score / (non_common_score + common_score + 1), 0.95)
            
        return classification, features, confidence

    def classify_sentences(self, sentences: List[str]) -> List[Dict]:
        """
        Classify a list of sentences.
        
        Args:
            sentences (List[str]): List of sentences to classify
            
        Returns:
            List[Dict]: List of classification results
        """
        results = []
        
        for i, sentence in enumerate(sentences):
            classification, features, confidence = self.classify_single_sentence(sentence)
            
            result = {
                'id': i + 1,
                'sentence': sentence,
                'classification': classification,
                'confidence': round(confidence, 3),
                'features': features,
                'explanation': self.get_explanation(classification, features)
            }
            results.append(result)
            
        return results

    def get_explanation(self, classification: str, features: Dict[str, bool]) -> str:
        """Generate explanation for the classification decision."""
        explanations = []
        
        if classification == "Non-Common":
            if features['has_personal_pronouns']:
                explanations.append("contains personal pronouns")
            if features['has_past_tense']:
                explanations.append("uses past tense or past indicators")
            if features['has_specific_entities']:
                explanations.append("mentions specific names, dates, or places")
            if features['has_preferences']:
                explanations.append("expresses personal preferences or opinions")
        else:
            if features['has_universal_patterns']:
                explanations.append("contains universal statement patterns")
            if not features['has_personal_pronouns'] and not features['has_past_tense']:
                explanations.append("lacks personal or temporal specificity")
                
        if explanations:
            return f"Classified as {classification} because it " + " and ".join(explanations)
        else:
            return f"Classified as {classification} based on overall sentence structure"

def run_test_cases():
    """Run test cases to demonstrate the classifier."""
    classifier = SentenceClassifier()
    
    # Test cases covering various scenarios
    test_sentences = [
        # Common sentences
        "Time waits for no one.",
        "Water is essential for life.",
        "Be kind to others.",
        "Hard work always pays off.",
        "Education is important for everyone.",
        "The sun rises in the east.",
        "Health is wealth.",
        "Practice makes perfect.",
        
        # Non-Common sentences
        "I met Riya in Delhi last week.",
        "My flight was delayed.",
        "I love mangoes more than apples.",
        "John visited Paris in 2023.",
        "We had dinner at that new restaurant.",
        "She completed her project yesterday.",
        "I think this movie is boring.",
        "Our team won the championship last year."
    ]
    
    print("=" * 60)
    print("SENTENCE CLASSIFICATION TEST RESULTS")
    print("=" * 60)
    
    results = classifier.classify_sentences(test_sentences)
    
    for result in results:
        print(f"\nSentence {result['id']}: {result['sentence']}")
        print(f"Classification: {result['classification']} (Confidence: {result['confidence']})")
        print(f"Explanation: {result['explanation']}")
        print("-" * 40)
    
    # Summary statistics
    common_count = sum(1 for r in results if r['classification'] == 'Common')
    non_common_count = len(results) - common_count
    
    print(f"\nSUMMARY:")
    print(f"Total sentences: {len(results)}")
    print(f"Common sentences: {common_count}")
    print(f"Non-Common sentences: {non_common_count}")
    print(f"Average confidence: {sum(r['confidence'] for r in results) / len(results):.3f}")

if __name__ == "__main__":
    run_test_cases()
