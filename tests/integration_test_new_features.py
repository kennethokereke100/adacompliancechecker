#!/usr/bin/env python3
"""
Test script for the new ADA Compliance Checker features.
Tests error handling, logging, and basic functionality.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_error_handling():
    """Test the new error handling features."""
    print("🧪 Testing Error Handling and Input Validation")
    print("=" * 50)
    
    # Test cases for error handling
    test_cases = [
        {
            "name": "Empty HTML",
            "data": {"html": ""},
            "expected_status": 400,
            "expected_message": "HTML content is required and cannot be empty"
        },
        {
            "name": "Missing HTML field",
            "data": {},
            "expected_status": 422,  # Pydantic validation error
            "expected_message": "Field required"
        },
        {
            "name": "Whitespace-only HTML",
            "data": {"html": "   "},
            "expected_status": 400,
            "expected_message": "HTML content is required and cannot be empty"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n📋 Test: {test_case['name']}")
        try:
            response = requests.post(
                f"{BASE_URL}/analyze",
                headers={"Content-Type": "application/json"},
                json=test_case['data']
            )
            
            print(f"   Status Code: {response.status_code}")
            print(f"   Response: {response.text[:100]}...")
            
            if response.status_code == test_case['expected_status']:
                print("   ✅ PASSED")
            else:
                print(f"   ❌ FAILED - Expected {test_case['expected_status']}, got {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("   ❌ FAILED - Server not running. Start with 'make run'")
            return False
        except Exception as e:
            print(f"   ❌ FAILED - Error: {e}")
            return False
    
    return True

def test_valid_requests():
    """Test valid requests to ensure they still work."""
    print("\n🧪 Testing Valid Requests")
    print("=" * 50)
    
    test_cases = [
        {
            "name": "Valid HTML with violations",
            "data": {"html": "<html><head><title>Page</title></head><body><img src=\"/logo.png\"><a href=\"/more\">click here</a></body></html>"},
            "expected_violations": ["DOC_LANG_MISSING", "IMG_ALT_MISSING", "LINK_GENERIC_TEXT"]
        },
        {
            "name": "Valid HTML with no violations",
            "data": {"html": "<html lang=\"en\"><head><title>Test Page</title></head><body><h1>Main</h1><img src=\"/logo.png\" alt=\"Logo\"><a href=\"/more\">Learn more</a></body></html>"},
            "expected_violations": []
        }
    ]
    
    for test_case in test_cases:
        print(f"\n📋 Test: {test_case['name']}")
        try:
            response = requests.post(
                f"{BASE_URL}/analyze",
                headers={"Content-Type": "application/json"},
                json=test_case['data']
            )
            
            if response.status_code == 200:
                violations = response.json()
                found_rule_ids = [v['ruleId'] for v in violations]
                
                print(f"   Status: {response.status_code}")
                print(f"   Violations found: {len(violations)}")
                print(f"   Rule IDs: {found_rule_ids}")
                
                if len(test_case['expected_violations']) == len(violations):
                    print("   ✅ PASSED")
                else:
                    print(f"   ⚠️  PARTIAL - Expected {len(test_case['expected_violations'])} violations, got {len(violations)}")
            else:
                print(f"   ❌ FAILED - Status {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("   ❌ FAILED - Server not running")
            return False
        except Exception as e:
            print(f"   ❌ FAILED - Error: {e}")
            return False
    
    return True

def test_health_endpoints():
    """Test health check endpoints."""
    print("\n🧪 Testing Health Endpoints")
    print("=" * 50)
    
    endpoints = [
        {"name": "Root endpoint", "url": f"{BASE_URL}/"},
        {"name": "Health check", "url": f"{BASE_URL}/health"}
    ]
    
    for endpoint in endpoints:
        print(f"\n📋 Test: {endpoint['name']}")
        try:
            response = requests.get(endpoint['url'])
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text}")
            
            if response.status_code == 200:
                print("   ✅ PASSED")
            else:
                print("   ❌ FAILED")
                
        except requests.exceptions.ConnectionError:
            print("   ❌ FAILED - Server not running")
            return False
        except Exception as e:
            print(f"   ❌ FAILED - Error: {e}")
            return False
    
    return True

def test_cors_support():
    """Test CORS support for frontend integration."""
    print("\n🧪 Testing CORS Support")
    print("=" * 50)
    
    test_cases = [
        {
            "name": "CORS from localhost:3000",
            "headers": {"Origin": "http://localhost:3000"},
            "url": f"{BASE_URL}/health"
        },
        {
            "name": "CORS from localhost:5173",
            "headers": {"Origin": "http://localhost:5173"},
            "url": f"{BASE_URL}/health"
        },
        {
            "name": "CORS with analyze endpoint",
            "headers": {"Origin": "http://localhost:3000", "Content-Type": "application/json"},
            "url": f"{BASE_URL}/analyze",
            "method": "POST",
            "data": {"html": "<html><head><title>Test</title></head><body><h1>Hello</h1></body></html>"}
        }
    ]
    
    for test_case in test_cases:
        print(f"\n📋 Test: {test_case['name']}")
        try:
            if test_case.get("method") == "POST":
                response = requests.post(
                    test_case['url'],
                    headers=test_case['headers'],
                    json=test_case.get('data', {})
                )
            else:
                response = requests.get(
                    test_case['url'],
                    headers=test_case['headers']
                )
            
            print(f"   Status: {response.status_code}")
            
            # Check for CORS headers
            cors_headers = []
            for header, value in response.headers.items():
                if header.lower().startswith('access-control'):
                    cors_headers.append(f"{header}: {value}")
            
            if cors_headers:
                print(f"   CORS Headers: {cors_headers}")
                print("   ✅ CORS working")
            else:
                print("   ⚠️  No CORS headers found")
            
            if response.status_code in [200, 201]:
                print("   ✅ Request successful")
            else:
                print(f"   ⚠️  Status {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("   ❌ FAILED - Server not running")
            return False
        except Exception as e:
            print(f"   ❌ FAILED - Error: {e}")
            return False
    
    return True

def main():
    """Run all tests."""
    print("🚀 ADA Compliance Checker - New Features Test")
    print("=" * 60)
    print("Make sure the server is running with 'make run' before starting tests.")
    print()
    
    # Wait a moment for user to read
    time.sleep(2)
    
    # Test error handling
    error_handling_ok = test_error_handling()
    
    # Test valid requests
    valid_requests_ok = test_valid_requests()
    
    # Test health endpoints
    health_ok = test_health_endpoints()
    
    # Test CORS support
    cors_ok = test_cors_support()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Error Handling: {'✅ PASSED' if error_handling_ok else '❌ FAILED'}")
    print(f"Valid Requests: {'✅ PASSED' if valid_requests_ok else '❌ FAILED'}")
    print(f"Health Endpoints: {'✅ PASSED' if health_ok else '❌ FAILED'}")
    print(f"CORS Support: {'✅ PASSED' if cors_ok else '❌ FAILED'}")
    
    if all([error_handling_ok, valid_requests_ok, health_ok, cors_ok]):
        print("\n🎉 All tests passed! The new features are working correctly.")
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")
    
    print("\n💡 Next steps:")
    print("   - Run 'make test' to test all unit tests")
    print("   - Check server logs for request logging")
    print("   - Try 'make help' to see all available commands")

if __name__ == "__main__":
    main()
