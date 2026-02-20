#!/usr/bin/env python
"""
Quick API Testing Script
Test authentication and API endpoints
"""
import requests
import json
import sys

BASE_URL = "http://localhost:8080"

def test_health():
    """Test health check endpoint"""
    print("\n🏥 Testing Health Check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✓ Health check passed")
            print(f"  Response: {response.json()}")
            return True
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_login(username="solar-ai", password="SuperSecurePass123!"):
    """Test login endpoint"""
    print(f"\n🔐 Testing Login ({username})...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/token",
            json={"username": username, "password": password}
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            print(f"✓ Login successful")
            print(f"  Token: {token[:50]}...")
            return token
        else:
            print(f"✗ Login failed: {response.status_code}")
            print(f"  Response: {response.text}")
            return None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def test_user_history(token):
    """Test protected user history endpoint"""
    print("\n📊 Testing User History (Protected Route)...")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{BASE_URL}/api/v1/user/analyse-history",
            headers=headers
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ User history retrieved")
            print(f"  History records: {len(data.get('history', []))}")
            return True
        else:
            print(f"✗ Failed: {response.status_code}")
            print(f"  Response: {response.text}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_signup(username="newuser123", password="NewPass123!"):
    """Test signup endpoint"""
    print(f"\n📝 Testing Sign Up ({username})...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/users",
            json={
                "fullname": "New Test User",
                "username": username,
                "password": password,
                "email": f"{username}@example.com"
            }
        )
        
        if response.status_code == 201:
            data = response.json()
            print(f"✓ Sign up successful")
            print(f"  User ID: {data.get('user_id')}")
            return True
        else:
            print(f"✗ Sign up failed: {response.status_code}")
            print(f"  Response: {response.text}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_wrong_url():
    """Test that wrong endpoint returns 404"""
    print("\n❌ Testing Wrong Endpoint (should be 404)...")
    try:
        response = requests.post(
            f"{BASE_URL}/auth/token",  # Wrong - missing /api/v1
            json={"username": "solar-ai", "password": "SuperSecurePass123!"}
        )
        
        if response.status_code == 404:
            print("✓ Confirmed: /auth/token returns 404")
            print(f"  This is the error you encountered!")
            print(f"  Use /api/v1/auth/token instead")
            return True
        else:
            print(f"⚠ Unexpected: Got {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    print("╔═════════════════════════════════════════════════════════════╗")
    print("║           API Testing Script                              ║")
    print("╚═════════════════════════════════════════════════════════════╝")
    
    print("\n⚠️  Make sure the application is running: python main.py\n")
    
    results = {}
    
    # Test health
    results["health"] = test_health()
    
    # Test wrong endpoint
    results["wrong_endpoint"] = test_wrong_url()
    
    # Test login
    token = test_login()
    results["login"] = token is not None
    
    # Test protected route (only if login succeeded)
    if token:
        results["user_history"] = test_user_history(token)
    
    # Test sign up (optional)
    results["signup"] = test_signup()
    
    # Summary
    print("\n╔═════════════════════════════════════════════════════════════╗")
    print("║                    TEST SUMMARY                            ║")
    print("╚═════════════════════════════════════════════════════════════╝\n")
    
    for test_name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"  {test_name:20} {status}")
    
    all_passed = all(results.values())
    print(f"\nOverall: {'✓ All tests passed' if all_passed else '✗ Some tests failed'}")
    
    if not all_passed:
        print("\n📝 Troubleshooting Tips:")
        print("1. Make sure the app is running: python main.py")
        print("2. Check that Neon PostgreSQL is accessible")
        print("3. Verify .env file has correct DATABASE_URL")
        print("4. Check AUTH_GUIDE.md for detailed information")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
