"""
API Testing Script for Sentence Classification System
Test all API endpoints to ensure they work correctly.
"""

import requests
import json
import time
import os
from typing import Dict, List

# Configuration
API_BASE_URL = "http://localhost:5000"
TEST_TIMEOUT = 30  # seconds

def test_health_check() -> bool:
    """Test the health check endpoint."""
    print("🔍 Testing health check endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data['message']}")
            return True
        else:
            print(f"❌ Health check failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check failed with error: {str(e)}")
        return False

def test_single_sentence_classification() -> bool:
    """Test single sentence classification."""
    print("\n🔍 Testing single sentence classification...")
    
    test_data = {
        "sentence": "Time waits for no one."
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/classify",
            json=test_data,
            timeout=TEST_TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success') and data.get('results'):
                result = data['results'][0]
                print(f"✅ Single sentence classification successful:")
                print(f"   Sentence: {result['sentence']}")
                print(f"   Classification: {result['classification']}")
                print(f"   Confidence: {result['confidence']:.3f}")
                return True
            else:
                print(f"❌ Unexpected response format: {data}")
                return False
        else:
            print(f"❌ Classification failed with status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Single sentence classification failed: {str(e)}")
        return False

def test_multiple_sentence_classification() -> bool:
    """Test multiple sentence classification."""
    print("\n🔍 Testing multiple sentence classification...")
    
    test_data = {
        "sentences": [
            "Water is essential for life.",
            "I met John yesterday.",
            "Practice makes perfect.",
            "My favorite food is pizza."
        ]
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/classify",
            json=test_data,
            timeout=TEST_TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success') and data.get('results'):
                results = data['results']
                print(f"✅ Multiple sentence classification successful:")
                print(f"   Processed {len(results)} sentences")
                
                for result in results:
                    print(f"   • \"{result['sentence']}\" → {result['classification']} ({result['confidence']:.3f})")
                
                return True
            else:
                print(f"❌ Unexpected response format: {data}")
                return False
        else:
            print(f"❌ Classification failed with status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Multiple sentence classification failed: {str(e)}")
        return False

def test_examples_endpoint() -> bool:
    """Test the examples endpoint."""
    print("\n🔍 Testing examples endpoint...")
    
    try:
        response = requests.get(f"{API_BASE_URL}/examples", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if 'common_sentences' in data and 'non_common_sentences' in data:
                common_count = len(data['common_sentences'])
                non_common_count = len(data['non_common_sentences'])
                print(f"✅ Examples endpoint successful:")
                print(f"   Common examples: {common_count}")
                print(f"   Non-common examples: {non_common_count}")
                return True
            else:
                print(f"❌ Unexpected response format: {data}")
                return False
        else:
            print(f"❌ Examples endpoint failed with status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Examples endpoint failed: {str(e)}")
        return False

def test_batch_classification() -> bool:
    """Test batch classification endpoint."""
    print("\n🔍 Testing batch classification...")
    
    test_data = {
        "batches": [
            {
                "name": "Universal Facts",
                "sentences": [
                    "The earth revolves around the sun.",
                    "Water freezes at 0 degrees Celsius."
                ]
            },
            {
                "name": "Personal Experiences", 
                "sentences": [
                    "I went to Paris last summer.",
                    "My sister bought a new car."
                ]
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/batch-classify",
            json=test_data,
            timeout=TEST_TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success') and data.get('batches'):
                batches = data['batches']
                print(f"✅ Batch classification successful:")
                print(f"   Processed {len(batches)} batches")
                
                for batch in batches:
                    print(f"   • {batch['batch_name']}: {batch['total_sentences']} sentences")
                
                return True
            else:
                print(f"❌ Unexpected response format: {data}")
                return False
        else:
            print(f"❌ Batch classification failed with status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Batch classification failed: {str(e)}")
        return False

def test_error_handling() -> bool:
    """Test API error handling."""
    print("\n🔍 Testing error handling...")
    
    # Test empty request
    try:
        response = requests.post(f"{API_BASE_URL}/classify", json={}, timeout=10)
        if response.status_code == 400:
            print("✅ Empty request properly rejected")
        else:
            print(f"❌ Empty request should return 400, got {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing failed: {str(e)}")
        return False
    
    # Test invalid endpoint
    try:
        response = requests.get(f"{API_BASE_URL}/nonexistent", timeout=10)
        if response.status_code == 404:
            print("✅ Invalid endpoint properly rejected")
        else:
            print(f"❌ Invalid endpoint should return 404, got {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing failed: {str(e)}")
        return False
    
    return True

def run_comprehensive_api_test():
    """Run all API tests."""
    print("🚀 SENTENCE CLASSIFICATION API TEST SUITE")
    print("=" * 80)
    
    # Wait for server to be ready
    print("Waiting for server to be ready...")
    max_attempts = 10
    for attempt in range(max_attempts):
        try:
            response = requests.get(f"{API_BASE_URL}/", timeout=2)
            if response.status_code == 200:
                print("✅ Server is ready!")
                break
        except:
            if attempt < max_attempts - 1:
                print(f"Attempt {attempt + 1}/{max_attempts} - Server not ready, waiting...")
                time.sleep(2)
            else:
                print("❌ Server is not responding. Please start the Flask server first.")
                print("Run: python app.py")
                return False
    
    # Run all tests
    tests = [
        ("Health Check", test_health_check),
        ("Single Sentence Classification", test_single_sentence_classification),
        ("Multiple Sentence Classification", test_multiple_sentence_classification),
        ("Examples Endpoint", test_examples_endpoint),
        ("Batch Classification", test_batch_classification),
        ("Error Handling", test_error_handling),
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed_tests += 1
            time.sleep(0.5)  # Small delay between tests
        except Exception as e:
            print(f"❌ {test_name} failed with unexpected error: {str(e)}")
    
    # Summary
    print("\n📊 TEST RESULTS SUMMARY")
    print("=" * 80)
    print(f"Tests passed: {passed_tests}/{total_tests}")
    print(f"Success rate: {passed_tests/total_tests*100:.1f}%")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! API is working correctly.")
        return True
    else:
        print(f"⚠️  {total_tests - passed_tests} test(s) failed. Check the output above.")
        return False

if __name__ == "__main__":
    # Check if server is running
    print("📋 Instructions:")
    print("1. Make sure the Flask server is running: python app.py")
    print("2. The server should be accessible at http://localhost:5000")
    print("3. Press Enter to continue with testing...")
    input()
    
    run_comprehensive_api_test()
