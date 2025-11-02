"""
Demo script to showcase the sentence classifier functionality.
Run this script to see the classifier in action with various test cases.
"""

from sentence_classifier import SentenceClassifier
import json

def run_comprehensive_demo():
    """Run a comprehensive demonstration of the classifier."""
    print("🤖 SENTENCE CLASSIFICATION DEMO")
    print("=" * 80)
    
    # Initialize classifier
    print("Initializing classifier...")
    classifier = SentenceClassifier()
    print("✓ Classifier initialized successfully\n")
    
    # Test cases organized by category
    test_cases = {
        "Universal Truths & Facts": [
            "Water boils at 100 degrees Celsius.",
            "The sun rises in the east and sets in the west.",
            "Gravity pulls objects toward the earth.",
            "All living things need oxygen to survive."
        ],
        
        "General Advice & Wisdom": [
            "Time waits for no one.",
            "Hard work always pays off.",
            "Be kind to others.",
            "Practice makes perfect.",
            "Health is wealth."
        ],
        
        "Personal Experiences": [
            "I met Riya in Delhi last week.",
            "My flight was delayed yesterday.",
            "We had dinner at that new Italian restaurant.",
            "She completed her project on time.",
            "I visited my grandmother during the holidays."
        ],
        
        "Personal Opinions & Preferences": [
            "I love mangoes more than apples.",
            "I think this movie is boring.",
            "My favorite color is blue.",
            "I believe chocolate ice cream is the best.",
            "I prefer tea over coffee."
        ],
        
        "Specific Events & Context": [
            "The meeting is scheduled for 3 PM today.",
            "John graduated from Harvard in 2020.",
            "Our team won the championship last year.",
            "The concert tickets cost $50 each.",
            "Microsoft released Windows 11 in 2021."
        ],
        
        "Mixed Test Cases": [
            "Education is important for everyone.",
            "I learned Python last summer.",
            "Money can't buy happiness.",
            "My car broke down on Highway 101.",
            "Patience is a virtue.",
            "We moved to New York in March."
        ]
    }
    
    all_results = []
    
    # Process each category
    for category, sentences in test_cases.items():
        print(f"📂 CATEGORY: {category}")
        print("-" * 60)
        
        results = classifier.classify_sentences(sentences)
        all_results.extend(results)
        
        for result in results:
            # Color coding for terminal output
            if result['classification'] == 'Common':
                color = '\033[92m'  # Green
                icon = '🌍'
            else:
                color = '\033[93m'  # Yellow
                icon = '👤'
            reset_color = '\033[0m'
            
            print(f"{icon} {color}{result['classification']}{reset_color} "
                  f"({result['confidence']:.3f}) - \"{result['sentence']}\"")
            print(f"   Reason: {result['explanation']}")
            print()
        
        print()
    
    # Generate summary statistics
    total_sentences = len(all_results)
    common_count = sum(1 for r in all_results if r['classification'] == 'Common')
    non_common_count = total_sentences - common_count
    avg_confidence = sum(r['confidence'] for r in all_results) / total_sentences
    
    print("📊 SUMMARY STATISTICS")
    print("=" * 80)
    print(f"Total sentences processed: {total_sentences}")
    print(f"Common sentences: {common_count} ({common_count/total_sentences*100:.1f}%)")
    print(f"Non-Common sentences: {non_common_count} ({non_common_count/total_sentences*100:.1f}%)")
    print(f"Average confidence: {avg_confidence:.3f}")
    print()
    
    # Feature analysis
    feature_stats = {}
    for result in all_results:
        for feature, value in result['features'].items():
            if feature not in feature_stats:
                feature_stats[feature] = {'true': 0, 'false': 0}
            feature_stats[feature]['true' if value else 'false'] += 1
    
    print("🔍 FEATURE ANALYSIS")
    print("=" * 80)
    for feature, stats in feature_stats.items():
        total = stats['true'] + stats['false']
        true_pct = stats['true'] / total * 100
        feature_name = feature.replace('_', ' ').title()
        print(f"{feature_name}: {stats['true']}/{total} ({true_pct:.1f}%) sentences")
    print()
    
    # Save results to JSON for further analysis
    with open('demo_results.json', 'w', encoding='utf-8') as f:
        json.dump({
            'summary': {
                'total_sentences': total_sentences,
                'common_count': common_count,
                'non_common_count': non_common_count,
                'average_confidence': avg_confidence
            },
            'results': all_results,
            'feature_statistics': feature_stats
        }, f, indent=2, ensure_ascii=False)
    
    print("💾 Results saved to 'demo_results.json'")
    print("\n🎉 Demo completed successfully!")

if __name__ == "__main__":
    run_comprehensive_demo()
