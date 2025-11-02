"""
Simplified Sentence Classification System
A lightweight version that works without heavy dependencies like spaCy.
"""

import re
import nltk
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag
from typing import List, Dict, Tuple
import json

class SimpleSentenceClassifier:
    """
    A rule-based sentence classifier using only NLTK.
    Classifies sentences as Common or Non-Common based on linguistic patterns.
    """
    
    def __init__(self):
        """Initialize the classifier with required NLP resources."""
        self.setup_nltk()
        
        # Define patterns and keywords for classification
        self.personal_pronouns = {
            'i', 'me', 'my', 'mine', 'myself', 'you', 'your', 'yours', 
            'yourself', 'he', 'him', 'his', 'himself', 'she', 'her', 
            'hers', 'herself', 'we', 'us', 'our', 'ours', 'ourselves'
        }
        
        # Past tense indicators
        self.past_indicators = {
            'was', 'were', 'had', 'did', 'went', 'came', 'saw', 'met', 
            'visited', 'traveled', 'yesterday', 'last', 'ago', 'earlier',
            'previous', 'before', 'then'
        }
        
        # Universal statement indicators
        self.universal_words = {
            'always', 'never', 'everyone', 'all', 'every', 'most', 
            'generally', 'usually', 'should', 'must', 'ought', 'need',
            'important', 'essential', 'necessary', 'crucial', 'vital'
        }
        
        # Personal preference indicators
        self.preference_words = {
            'love', 'hate', 'like', 'dislike', 'prefer', 'enjoy', 'favorite',
            'think', 'believe', 'feel', 'opinion', 'personally', 'prefer'
        }
        
        # Specific entity patterns (names, dates, places)
        self.name_patterns = [
            r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b',  # Full names like "John Smith"
            r'\b[A-Z][a-z]+\b(?=\s+(visited|met|saw|called|went))',  # Names before actions
        ]
        
        self.date_patterns = [
            r'\b\d{4}\b',  # Years like 2023
            r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\b',
            r'\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b',
            r'\b(today|tomorrow|yesterday)\b'
        ]
        
        self.place_patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+(City|Street|Road|Avenue|Park|Beach|Airport))\b',
            r'\b(in|to|from|at)\s+[A-Z][a-z]+\b'  # Preposition + proper noun
        ]

    def setup_nltk(self):
        """Download required NLTK data if not present."""
        required_data = [
            ('tokenizers/punkt', 'punkt'),
            ('taggers/averaged_perceptron_tagger', 'averaged_perceptron_tagger'),
            ('corpora/stopwords', 'stopwords'),
        ]
        
        for path, name in required_data:
            try:
                nltk.data.find(path)
            except LookupError:
                print(f"Downloading NLTK {name}...")
                nltk.download(name, quiet=True)

    def has_personal_pronouns(self, sentence: str) -> bool:
        """Check if sentence contains personal pronouns."""
        words = [word.lower() for word in word_tokenize(sentence)]
        return any(word in self.personal_pronouns for word in words)

    def has_past_tense_indicators(self, sentence: str) -> bool:
        """Check if sentence contains past tense indicators."""
        words = [word.lower() for word in word_tokenize(sentence)]
        
        # Check for past tense verbs using POS tagging
        try:
            pos_tags = pos_tag(words)
            has_past_verb = any(tag == 'VBD' for word, tag in pos_tags)
        except:
            has_past_verb = False
        
        # Check for past indicators
        has_past_indicator = any(word in self.past_indicators for word in words)
        
        return has_past_verb or has_past_indicator

    def has_universal_patterns(self, sentence: str) -> bool:
        """Check if sentence contains universal statement patterns."""
        words = [word.lower() for word in word_tokenize(sentence)]
        return any(word in self.universal_words for word in words)

    def has_preference_indicators(self, sentence: str) -> bool:
        """Check if sentence expresses personal preferences."""
        words = [word.lower() for word in word_tokenize(sentence)]
        return any(word in self.preference_words for word in words)

    def has_specific_entities(self, sentence: str) -> bool:
        """Check if sentence contains specific entities using regex patterns."""
        # Check for names
        for pattern in self.name_patterns:
            if re.search(pattern, sentence):
                return True
        
        # Check for dates
        for pattern in self.date_patterns:
            if re.search(pattern, sentence, re.IGNORECASE):
                return True
        
        # Check for places
        for pattern in self.place_patterns:
            if re.search(pattern, sentence):
                return True
        
        return False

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
        if not features['has_preferences'] and not features['has_specific_entities']:
            common_score += 1
            
        # Determine classification
        total_score = non_common_score + common_score
        if total_score == 0:
            total_score = 1  # Avoid division by zero
            
        if non_common_score > common_score:
            classification = "Non-Common"
            confidence = min(non_common_score / total_score, 0.95)
        else:
            classification = "Common"
            confidence = min(max(common_score / total_score, 0.5), 0.95)
            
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
            if not sentence or not sentence.strip():
                continue
                
            classification, features, confidence = self.classify_single_sentence(sentence.strip())
            
            result = {
                'id': i + 1,
                'sentence': sentence.strip(),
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
                explanations.append("contains personal pronouns (I, you, we, etc.)")
            if features['has_past_tense']:
                explanations.append("uses past tense or past time indicators")
            if features['has_specific_entities']:
                explanations.append("mentions specific names, dates, or places")
            if features['has_preferences']:
                explanations.append("expresses personal preferences or opinions")
        else:
            if features['has_universal_patterns']:
                explanations.append("contains universal statement words (always, everyone, should, etc.)")
            if not features['has_personal_pronouns'] and not features['has_past_tense']:
                explanations.append("lacks personal or temporal specificity")
            if not features['has_preferences'] and not features['has_specific_entities']:
                explanations.append("avoids personal opinions and specific references")
                
        if explanations:
            return f"Classified as {classification} because it " + " and ".join(explanations)
        else:
            return f"Classified as {classification} based on overall sentence structure"

def run_test_cases():
    """Run comprehensive test cases to demonstrate the classifier."""
    classifier = SimpleSentenceClassifier()
    
    # Test cases covering various scenarios
    test_categories = {
        "Universal Facts": [
            "Time waits for no one.",
            "Water is essential for life.",
            "The sun rises in the east.",
            "Education is important for everyone.",
        ],
        "General Advice": [
            "Be kind to others.",
            "Hard work always pays off.",
            "Practice makes perfect.",
            "Health is wealth.",
        ],
        "Personal Experiences": [
            "I met Riya in Delhi last week.",
            "My flight was delayed.",
            "We had dinner at that new restaurant.",
            "She completed her project yesterday.",
        ],
        "Personal Preferences": [
            "I love mangoes more than apples.",
            "I think this movie is boring.",
            "My favorite color is blue.",
            "I prefer tea over coffee.",
        ],
        "Specific Events": [
            "John visited Paris in 2023.",
            "The meeting is scheduled for Monday.",
            "Our team won the championship last year.",
            "Microsoft released Windows 11 recently.",
        ]
    }
    
    print("🤖 SENTENCE CLASSIFICATION DEMONSTRATION")
    print("=" * 80)
    
    all_results = []
    
    for category, sentences in test_categories.items():
        print(f"\n📂 CATEGORY: {category}")
        print("-" * 60)
        
        results = classifier.classify_sentences(sentences)
        all_results.extend(results)
        
        for result in results:
            # Simple color indicators for console
            icon = "🌍" if result['classification'] == 'Common' else "👤"
            print(f"{icon} {result['classification']} ({result['confidence']:.3f}) - \"{result['sentence']}\"")
            print(f"   📝 {result['explanation']}")
            
            # Show features
            active_features = [k.replace('has_', '').replace('_', ' ') 
                             for k, v in result['features'].items() if v]
            if active_features:
                print(f"   🔍 Features: {', '.join(active_features)}")
            print()
    
    # Generate summary
    total = len(all_results)
    common_count = sum(1 for r in all_results if r['classification'] == 'Common')
    non_common_count = total - common_count
    avg_confidence = sum(r['confidence'] for r in all_results) / total
    
    print("\n📊 SUMMARY STATISTICS")
    print("=" * 80)
    print(f"Total sentences processed: {total}")
    print(f"🌍 Common sentences: {common_count} ({common_count/total*100:.1f}%)")
    print(f"👤 Non-Common sentences: {non_common_count} ({non_common_count/total*100:.1f}%)")
    print(f"⭐ Average confidence: {avg_confidence:.3f}")
    
    # Save results
    try:
        with open('test_results.json', 'w', encoding='utf-8') as f:
            json.dump({
                'summary': {
                    'total_sentences': total,
                    'common_count': common_count,
                    'non_common_count': non_common_count,
                    'average_confidence': avg_confidence
                },
                'results_by_category': {cat: classifier.classify_sentences(sents) 
                                      for cat, sents in test_categories.items()}
            }, f, indent=2, ensure_ascii=False)
        print(f"💾 Detailed results saved to 'test_results.json'")
    except Exception as e:
        print(f"⚠️ Could not save results: {e}")
    
    print("\n🎉 Demonstration completed successfully!")
    return all_results

if __name__ == "__main__":
    run_test_cases()
