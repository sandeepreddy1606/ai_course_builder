"""Quick test script to verify auth endpoints work"""
import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000/api"

def test_auth():
    print("\n" + "="*60)
    print("Testing Authentication Endpoints")
    print("="*60)
    
    # Generate unique username
    timestamp = datetime.now().strftime("%H%M%S")
    test_user = {
        "username": f"testuser_{timestamp}",
        "email": f"test_{timestamp}@example.com",
        "password": "TestPassword123!"
    }
    
    # Test 1: Register
    print(f"\n1. Testing Registration with username: {test_user['username']}")
    try:
        resp = requests.post(f"{BASE_URL}/auth/register", json=test_user)
        print(f"   Status: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            print(f"   ✓ Registration successful")
            print(f"   Token: {data.get('token', 'N/A')[:50]}...")
            print(f"   User ID: {data.get('user', {}).get('id', 'N/A')}")
        else:
            print(f"   ✗ Registration failed: {resp.text}")
            return
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return
    
    # Test 2: Login
    print(f"\n2. Testing Login")
    try:
        login_data = {
            "username": test_user["username"],
            "password": test_user["password"]
        }
        resp = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        print(f"   Status: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            token = data.get("token")
            print(f"   ✓ Login successful")
            print(f"   Token: {token[:50]}...")
            
            # Test 3: Access protected endpoint
            print(f"\n3. Testing Protected Endpoint (GET /courses)")
            headers = {"Authorization": f"Bearer {token}"}
            resp = requests.get(f"{BASE_URL}/courses", headers=headers)
            print(f"   Status: {resp.status_code}")
            if resp.status_code == 200:
                courses = resp.json()
                print(f"   ✓ Protected endpoint accessible")
                print(f"   Courses count: {len(courses)}")
            else:
                print(f"   ✗ Failed: {resp.text}")
        else:
            print(f"   ✗ Login failed: {resp.text}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    # Test 4: Login with wrong password
    print(f"\n4. Testing Login with Wrong Password")
    try:
        wrong_login = {
            "username": test_user["username"],
            "password": "WrongPassword123!"
        }
        resp = requests.post(f"{BASE_URL}/auth/login", json=wrong_login)
        print(f"   Status: {resp.status_code}")
        if resp.status_code == 401:
            print(f"   ✓ Correctly rejected invalid credentials")
        else:
            print(f"   ✗ Unexpected status: {resp.text}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print("\n" + "="*60)
    print("Authentication Tests Complete")
    print("="*60 + "\n")

if __name__ == "__main__":
    test_auth()
