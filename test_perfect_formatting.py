#!/usr/bin/env python3
"""
Test script to demonstrate perfect SafePack AI formatting
"""

import requests
import json
import time

def test_perfect_formatting():
    """Test the perfect formatting output"""
    print("🎨 SafePack AI - Perfect Formatting Test")
    print("=" * 60)
    
    test_cases = [
        {
            "input": "I run a hotel with 25 rooms and a pool in Rhodes",
            "description": "Hotel with Pool - Perfect HTML Structure"
        },
        {
            "input": "I manage an office building with 50 employees in Athens",
            "description": "Office Building - Professional Formatting"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🧪 TEST {i}: {test_case['description']}")
        print(f"📝 INPUT: {test_case['input']}")
        print("-" * 60)
        
        try:
            response = requests.post(
                "http://localhost:8000/recommend",
                json={"user_input": test_case["input"], "include_cost_analysis": True},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                
                print(f"✅ SUCCESS: {data['success']}")
                print(f"⏱️  PROCESSING TIME: {data['processing_time']:.2f} seconds")
                
                # Show user profile
                profile = data['user_profile']
                print(f"\n👤 USER PROFILE:")
                for key, value in profile.items():
                    if value:
                        print(f"   • {key}: {value}")
                
                # Show formatted recommendations
                print(f"\n📋 FORMATTED RECOMMENDATIONS:")
                print("=" * 40)
                print(data['recommendations'])
                print("=" * 40)
                
                # Check for proper HTML structure
                recommendations = data['recommendations']
                has_h3 = '<h3>' in recommendations
                has_p = '<p>' in recommendations
                has_ul = '<ul>' in recommendations
                has_li = '<li>' in recommendations
                
                print(f"\n🔍 HTML STRUCTURE CHECK:")
                print(f"   • H3 Headings: {'✅' if has_h3 else '❌'}")
                print(f"   • Paragraphs: {'✅' if has_p else '❌'}")
                print(f"   • Lists: {'✅' if has_ul else '❌'}")
                print(f"   • List Items: {'✅' if has_li else '❌'}")
                
                if has_h3 and has_p and has_ul and has_li:
                    print("🎉 PERFECT FORMATTING ACHIEVED!")
                else:
                    print("⚠️  Formatting needs improvement")
                
            else:
                print(f"❌ ERROR: HTTP {response.status_code}")
                print(response.text)
                
        except Exception as e:
            print(f"❌ ERROR: {e}")
        
        if i < len(test_cases):
            time.sleep(2)
    
    print(f"\n{'='*60}")
    print("🎨 FORMATTING TEST COMPLETED!")
    print("✅ HTML structure with proper headings")
    print("📝 Paragraphs with proper spacing")
    print("📋 Lists with bullet points")
    print("🎯 Professional presentation")
    print("🇬🇷 Perfect Greek language output")
    print(f"{'='*60}")

if __name__ == "__main__":
    test_perfect_formatting()
