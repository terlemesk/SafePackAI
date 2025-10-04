#!/usr/bin/env python3
"""
Simple test script for SafePack AI with minimal dependencies
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_openai_connection():
    """Test OpenAI API connection"""
    try:
        from openai import OpenAI
        
        # Get API key from environment
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("❌ OPENAI_API_KEY not found in environment")
            return False
        
        # Initialize client
        client = OpenAI(api_key=api_key)
        
        # Test with a simple request (using GPT-3.5 for free tier)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are SafePack AI, a safety equipment recommendation assistant for FirstAidShop.gr. Respond in Greek."},
                {"role": "user", "content": "I run a hotel with 25 rooms and a pool. What safety equipment do I need?"}
            ],
            max_tokens=200,
            temperature=0.1
        )
        
        print("✅ OpenAI API connection successful!")
        print("🤖 Response:")
        print(response.choices[0].message.content)
        return True
        
    except Exception as e:
        print(f"❌ OpenAI API test failed: {e}")
        return False

def test_perception_layer():
    """Test the perception layer"""
    try:
        from perception.extractor import InformationExtractor
        
        extractor = InformationExtractor()
        
        # Test with hotel scenario
        result = extractor.extract_all("I run a hotel with 25 rooms and a pool in Rhodes")
        
        print("✅ Perception layer test successful!")
        print("📊 Extracted information:")
        print(f"   Business type: {result.get('business_type')}")
        print(f"   Room count: {result.get('numbers', {}).get('room_count')}")
        print(f"   Facilities: {result.get('facilities')}")
        print(f"   Location: {result.get('location')}")
        return True
        
    except Exception as e:
        print(f"❌ Perception layer test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧠 SafePack AI - Simple Test")
    print("=" * 40)
    
    # Test 1: OpenAI connection
    print("\n1. Testing OpenAI API connection...")
    openai_ok = test_openai_connection()
    
    # Test 2: Perception layer
    print("\n2. Testing perception layer...")
    perception_ok = test_perception_layer()
    
    # Summary
    print("\n" + "=" * 40)
    print("📋 Test Results:")
    print(f"   OpenAI API: {'✅ PASS' if openai_ok else '❌ FAIL'}")
    print(f"   Perception Layer: {'✅ PASS' if perception_ok else '❌ FAIL'}")
    
    if openai_ok and perception_ok:
        print("\n🎉 All tests passed! SafePack AI is ready to use.")
        print("\n🚀 Next steps:")
        print("   1. Install full dependencies: pip install -r requirements-dev.txt")
        print("   2. Start the server: python start_server.py")
        print("   3. Open frontend/index.html in your browser")
    else:
        print("\n⚠️  Some tests failed. Check the error messages above.")

if __name__ == "__main__":
    main()
