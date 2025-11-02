"""
Quick API test script to verify the sentence classification system is working
"""

import requests
import json

def test_api():
    base_url = "http://localhost:5000"
    
    print("🔍 Testing Sentence Classification API")
    print("=" * 50)
    
    # Test 1: Health check
    print("1. Testing health check...")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Server is healthy: {data['message']}")
        else:
            print(f"   ❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Health check error: {e}")
        return False
    
    # Test 2: Single sentence classification
    print("\n2. Testing single sentence classification...")
    test_data = {"sentence": "Time waits for no one."}
    try:
        response = requests.post(f"{base_url}/classify", json=test_data)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                result = data['results'][0]
                print(f"   ✅ Classification successful:")
                print(f"      Sentence: '{result['sentence']}'")
                print(f"      Classification: {result['classification']}")
                print(f"      Confidence: {result['confidence']:.3f}")
            else:
                print(f"   ❌ Classification failed: {data}")
        else:
            print(f"   ❌ Request failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Classification error: {e}")
    
    # Test 3: Multiple sentence classification
    print("\n3. Testing multiple sentence classification...")
    test_data = {
        "sentences": [
            "Water is essential for life.",
            "I met John yesterday.",
            "Practice makes perfect."
        ]
    }
    try:
        response = requests.post(f"{base_url}/classify", json=test_data)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"   ✅ Multiple classification successful:")
                for result in data['results']:
                    classification = result['classification']
                    icon = "🌍" if classification == "Common" else "👤"
                    print(f"      {icon} '{result['sentence']}' → {classification} ({result['confidence']:.3f})")
            else:
                print(f"   ❌ Multiple classification failed: {data}")
        else:
            print(f"   ❌ Request failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Multiple classification error: {e}")
    
    # Test 4: Examples endpoint
    print("\n4. Testing examples endpoint...")
    try:
        response = requests.get(f"{base_url}/examples")
        if response.status_code == 200:
            data = response.json()
            common_count = len(data.get('common_sentences', []))
            non_common_count = len(data.get('non_common_sentences', []))
            print(f"   ✅ Examples loaded: {common_count} common, {non_common_count} non-common")
        else:
            print(f"   ❌ Examples failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Examples error: {e}")
    
    print("\n🎉 API testing completed!")
    return True

if __name__ == "__main__":
    test_api()
