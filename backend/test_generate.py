"""Test course generation endpoint"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

# First, login to get a token
print("1. Logging in...")
login_resp = requests.post(f"{BASE_URL}/auth/login", json={
    "username": "testuser",
    "password": "test123"
})

if login_resp.status_code != 200:
    print(f"Login failed: {login_resp.status_code}")
    print(f"Response: {login_resp.text}")
    print("\nTrying to register first...")
    
    reg_resp = requests.post(f"{BASE_URL}/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "test123"
    })
    print(f"Register status: {reg_resp.status_code}")
    if reg_resp.status_code == 200:
        login_resp = reg_resp
    else:
        print(f"Register response: {reg_resp.text}")
        exit(1)

token = login_resp.json().get("token")
print(f"✓ Got token: {token[:30]}...")

# Test course generation
print("\n2. Testing course generation for 'java'...")
headers = {"Authorization": f"Bearer {token}"}
gen_resp = requests.post(
    f"{BASE_URL}/courses/generate",
    json={"topic": "java"},
    headers=headers,
    timeout=60
)

print(f"Status: {gen_resp.status_code}")
print(f"Response: {gen_resp.text[:500]}")

if gen_resp.status_code == 200:
    print("\n✓ Course generated successfully!")
    course = gen_resp.json()
    print(f"Title: {course.get('title')}")
    print(f"Lessons: {len(course.get('lessons', []))}")
else:
    print(f"\n✗ Generation failed!")
    try:
        error = gen_resp.json()
        print(f"Error detail: {error}")
    except:
        pass
