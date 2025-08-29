#!/usr/bin/env python3
"""
Test script for the ADA Compliance Checker analyzer.
Demonstrates the rule engine with various HTML inputs.
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_analyzer():
    """Test the analyzer with various HTML inputs."""
    
    test_cases = [
        {
            "name": "Missing lang and title",
            "html": "<html><head></head><body><h1>Hello</h1></body></html>",
            "expected_violations": ["DOC_LANG_MISSING", "DOC_TITLE_MISSING"]
        },
        {
            "name": "Empty lang attribute",
            "html": "<html lang=\"\"><head><title>Test Page</title></head><body><h1>Hello</h1></body></html>",
            "expected_violations": ["DOC_LANG_MISSING"]
        },
        {
            "name": "Empty title",
            "html": "<html lang=\"en\"><head><title></title></head><body><h1>Hello</h1></body></html>",
            "expected_violations": ["DOC_TITLE_MISSING"]
        },
        {
            "name": "Valid HTML",
            "html": "<html lang=\"en\"><head><title>Test Page</title></head><body><h1>Hello</h1></body></html>",
            "expected_violations": []
        },
        {
            "name": "Missing image alt and generic link",
            "html": "<html lang=\"en\"><head><title>Page</title></head><body><img src=\"/logo.png\"><p><a href=\"/more\">click here</a></p></body></html>",
            "expected_violations": ["IMG_ALT_MISSING", "LINK_GENERIC_TEXT"]
        },
        {
            "name": "Long alt text and generic link",
            "html": "<html lang=\"en\"><head><title>Page</title></head><body><img src=\"/logo.png\" alt=\"This is a very long alt text that exceeds the recommended length of 120 characters and should trigger the IMG_ALT_LENGTH violation because it is too verbose for screen readers to process efficiently\"><p><a href=\"/more\">read more</a></p></body></html>",
            "expected_violations": ["IMG_ALT_LENGTH", "LINK_GENERIC_TEXT"]
        },
        {
            "name": "Multiple violations",
            "html": "<html lang=\"en\"><head><title>Page</title></head><body><img src=\"/logo.png\"><img src=\"/banner.jpg\"><p><a href=\"/more\">click here</a> and <a href=\"/about\">read more</a></p></body></html>",
            "expected_violations": ["IMG_ALT_MISSING", "IMG_ALT_MISSING", "LINK_GENERIC_TEXT", "LINK_GENERIC_TEXT"]
        },
        {
            "name": "Heading order violations",
            "html": "<html lang=\"en\"><head><title>Page</title></head><body><h1>Main</h1><h3>Skipped h2</h3><h1>Second h1</h1></body></html>",
            "expected_violations": ["HEADING_ORDER", "HEADING_MULTIPLE_H1", "HEADING_MULTIPLE_H1"]
        },
        {
            "name": "Color contrast violation",
            "html": "<html lang=\"en\"><head><title>Page</title></head><body><p style=\"color: #90EE90; background-color: #228B22;\">Low contrast text</p></body></html>",
            "expected_violations": ["COLOR_CONTRAST"]
        },
        {
            "name": "All rules working together",
            "html": "<html><head><title>Page</title></head><body><h1>Main</h1><h3>Skipped</h3><h1>Second</h1><img src=\"/logo.png\"><p style=\"color: lightgreen; background-color: green;\">Low contrast</p><a href=\"/more\">click here</a></body></html>",
            "expected_violations": ["DOC_LANG_MISSING", "HEADING_ORDER", "HEADING_MULTIPLE_H1", "HEADING_MULTIPLE_H1", "IMG_ALT_MISSING", "COLOR_CONTRAST", "LINK_GENERIC_TEXT"]
        }
    ]
    
    print("🧪 Testing ADA Compliance Checker Analyzer\n")
    
    for test_case in test_cases:
        print(f"📋 Test: {test_case['name']}")
        print(f"📄 HTML: {test_case['html'][:50]}...")
        
        try:
            response = requests.post(
                f"{BASE_URL}/analyze",
                headers={"Content-Type": "application/json"},
                json={"html": test_case['html']}
            )
            
            if response.status_code == 200:
                violations = response.json()
                found_rule_ids = [v['ruleId'] for v in violations]
                
                print(f"✅ Response: {len(violations)} violations found")
                if violations:
                    for violation in violations:
                        print(f"   ❌ {violation['ruleId']}: {violation['message']}")
                
                # Check if expected violations match
                if set(found_rule_ids) == set(test_case['expected_violations']):
                    print("   ✅ Test PASSED")
                else:
                    print(f"   ❌ Test FAILED - Expected: {test_case['expected_violations']}, Got: {found_rule_ids}")
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection Error: Make sure the server is running with 'uvicorn backend.app:app --reload'")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()

if __name__ == "__main__":
    test_analyzer()
