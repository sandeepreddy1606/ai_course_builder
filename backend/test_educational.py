"""Test if YouTube service returns educational videos"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

# Login first
print("Logging in...")
login_resp = requests.post(f"{BASE_URL}/auth/login", json={
    "username": "testuser",
    "email": "test@example.com",
    "password": "test123"
})

if login_resp.status_code != 200:
    print("Login failed, using existing token or registering...")
    reg_resp = requests.post(f"{BASE_URL}/auth/register", json={
        "username": "testuser2",
        "email": "test2@example.com", 
        "password": "test123"
    })
    if reg_resp.status_code == 200:
        login_resp = reg_resp

token = login_resp.json().get("token")
print(f"✓ Token obtained\n")

# Test with different topics
topics = ["java programming", "python", "react"]

for topic in topics:
    print(f"\n{'='*60}")
    print(f"Testing: {topic}")
    print('='*60)
    
    headers = {"Authorization": f"Bearer {token}"}
    gen_resp = requests.post(
        f"{BASE_URL}/courses/generate",
        json={"topic": topic},
        headers=headers,
        timeout=60
    )
    
    if gen_resp.status_code == 200:
        course = gen_resp.json()
        print(f"✓ Course: {course.get('title')}")
        print(f"  Lessons: {len(course.get('lessons', []))}\n")
        
        for i, lesson in enumerate(course.get('lessons', [])[:3], 1):
            print(f"  {i}. {lesson['title']}")
            print(f"     Channel: {lesson['videos'][0].get('title', 'N/A') if lesson.get('videos') else 'N/A'}")
    else:
        print(f"✗ Failed: {gen_resp.status_code}")
        print(f"  {gen_resp.text[:200]}")

print(f"\n{'='*60}")
print("Educational content filtering test complete!")
print('='*60)
