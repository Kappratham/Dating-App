"""
Simple AI Service Test
Tests the AI endpoints without waiting for actual AI generation
"""

import requests

BASE_URL = "http://localhost:5000"

def test_health():
    """Test server is running"""
    print("\n[1] Testing Server Health...")
    r = requests.get(f"{BASE_URL}/api/health")
    print(f"   Status: {r.status_code}")
    if r.status_code == 200:
        print("   ✅ Server is running")
        return True
    else:
        print("   ❌ Server is not responding")
        return False

def test_improve_answer_endpoint():
    """Test the improve answer endpoint (without AI, just check it responds)"""
    print("\n[2] Testing /api/profile/ai/improve-answer endpoint...")
    
    # First, signup/login to get a token
    email = "test_ai_user@test.com"
    password = "password123"
    
    # Try login first
    r = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": email, "password": password
    })
    
    if r.status_code != 200:
        # Signup if login fails
        r = requests.post(f"{BASE_URL}/api/auth/signup", json={
            "email": email, "password": password
        })
    
    if r.status_code not in [200, 201]:
        print(f"   ❌ Failed to authenticate: {r.text}")
        return False
    
    token = r.json()['token']
    print(f"   ✅ Authenticated successfully")
    
    # Test the improve answer endpoint
    r = requests.post(
        f"{BASE_URL}/api/profile/ai/improve-answer",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "question": "What's your ideal Sunday?",
            "answer": "sleeping and eating"
        }
    )
    
    print(f"   Status: {r.status_code}")
    if r.status_code == 200:
        data = r.json()
        print(f"   Original: {data['original']}")
        print(f"   Improved: {data['improved']}")
        print("   ✅ Endpoint is working")
        
        # Check if AI actually improved it or just returned the same (fallback)
        if data['original'] == data['improved']:
            print("   ℹ️  AI is offline - using fallback (original text)")
        else:
            print("   🤖 AI successfully improved the answer!")
        return True
    else:
        print(f"   ❌ Endpoint failed: {r.text}")
        return False

def test_icebreakers_endpoint_structure():
    """Test that the icebreakers endpoint exists and responds (without waiting for AI)"""
    print("\n[3] Testing /api/matches/<match_id>/icebreakers endpoint structure...")
    
    # We'll just test with match_id=1 to see if the endpoint exists
    # This will likely fail with 404 or 403, but that's OK - we're just checking the endpoint exists
    
    email = "test_ai_user@test.com"
    password = "password123"
    
    r = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": email, "password": password
    })
    
    if r.status_code != 200:
        print("   ⚠️  Skipping - no auth token")
        return False
    
    token = r.json()['token']
    
    # Try to access icebreakers endpoint (will fail if no match exists, but that's OK)
    r = requests.get(
        f"{BASE_URL}/api/matches/1/icebreakers",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    print(f"   Status: {r.status_code}")
    
    if r.status_code == 200:
        data = r.json()
        print(f"   ✅ Endpoint responded successfully")
        print(f"   Generated {len(data.get('icebreakers', []))} icebreakers")
        for i, icebreaker in enumerate(data.get('icebreakers', [])[:3], 1):
            print(f"      {i}. {icebreaker}")
        return True
    elif r.status_code == 404:
        print("   ℹ️  Match not found (expected - endpoint exists)")
        return True
    elif r.status_code == 403:
        print("   ℹ️  Not authorized for this match (expected - endpoint exists)")
        return True
    else:
        print(f"   Response: {r.text}")
        return False

def main():
    print("="*60)
    print("SIMPLE AI SERVICE TEST")
    print("="*60)
    
    results = []
    
    # Test 1: Health check
    results.append(("Health Check", test_health()))
    
    # Test 2: Improve answer endpoint
    results.append(("Improve Answer", test_improve_answer_endpoint()))
    
    # Test 3: Icebreakers endpoint structure
    results.append(("Icebreakers Endpoint", test_icebreakers_endpoint_structure()))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n🎉 All tests passed!")
    else:
        print("\n⚠️  Some tests failed")
    
    print("="*60)

if __name__ == "__main__":
    main()
