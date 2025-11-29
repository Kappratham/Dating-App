import requests
import json

BASE_URL = "http://localhost:5000"

print("="*60)
print("TESTING AI SERVICE")
print("="*60)

# Step 1: Signup/Login
print("\n[1] Getting authentication token...")
try:
    r = requests.post(f"{BASE_URL}/api/auth/signup", json={
        "email": "aitest@test.com",
        "password": "password123"
    })
    if r.status_code == 201:
        token = r.json()['token']
        print(f"✅ Signed up successfully")
    elif r.status_code == 409:
        # User exists, login
        r = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "aitest@test.com",
            "password": "password123"
        })
        token = r.json()['token']
        print(f"✅ Logged in successfully")
    else:
        print(f"❌ Auth failed: {r.text}")
        exit(1)
    
    print(f"Token: {token[:50]}...")
    
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

# Step 2: Test Improve Answer
print("\n[2] Testing /api/profile/ai/improve-answer...")
try:
    r = requests.post(
        f"{BASE_URL}/api/profile/ai/improve-answer",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "question": "What's your ideal Sunday?",
            "answer": "sleeping and eating pizza"
        }
    )
    
    print(f"Status: {r.status_code}")
    
    if r.status_code == 200:
        data = r.json()
        print(f"\n📝 Question: {data['question']}")
        print(f"📄 Original: {data['original']}")
        print(f"✨ Improved: {data['improved']}")
        
        if data['original'] == data['improved']:
            print("\nℹ️  AI is offline - returned original (fallback mode)")
        else:
            print("\n🤖 AI successfully improved the answer!")
    else:
        print(f"❌ Failed: {r.text}")
        
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "="*60)
print("TEST COMPLETE")
print("="*60)
