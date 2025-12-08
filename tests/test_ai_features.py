

import requests
import sys
import time

BASE_URL = "http://localhost:5000"

def signup_and_get_token(email, password):
    # Try login first
    r = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": email, "password": password
    })
    if r.status_code == 200:
        return r.json()['token']
    
    # If not, signup
    r = requests.post(f"{BASE_URL}/api/auth/signup", json={
        "email": email, "password": password
    })
    if r.status_code == 201:
        return r.json()['token']
    return None

def test_improve_answer(token):
    print("\n[AI] Testing Answer Improvement...")
    question = "What is your ideal Sunday?"
    answer = "sleeping and eating"
    
    r = requests.post(
        f"{BASE_URL}/api/profile/ai/improve-answer",
        headers={"Authorization": f"Bearer {token}"},
        json={"question": question, "answer": answer}
    )
    
    print(f"  Status: {r.status_code}")
    if r.status_code == 200:
        data = r.json()
        print(f"  Original: {data['original']}")
        print(f"  Improved: {data['improved']}")
        if data['original'] == data['improved']:
            print("  (AI might be offline or returned same result, which is valid fallback)")
    else:
        print(f"  Error: {r.text}")

def test_icebreakers(token, match_id):
    print(f"\n[AI] Testing Icebreakers for Match {match_id}...")
    r = requests.get(
        f"{BASE_URL}/api/matches/{match_id}/icebreakers",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    print(f"  Status: {r.status_code}")
    if r.status_code == 200:
        data = r.json()
        icebreakers = data.get('icebreakers', [])
        print(f"  Generated {len(icebreakers)} icebreakers:")
        for ib in icebreakers:
            print(f"   - {ib}")
    else:
        print(f"  Error: {r.text}")

def main():
    print("="*60)
    print("TEST: AI FEATURES")
    print("="*60)
    
    # 1. Auth
    email = "ai_tester@test.com"
    token = signup_and_get_token(email, "password123")
    if not token:
        print("❌ Could not authenticate")
        return

    # 2. Test Improve Answer (Profile route)
    test_improve_answer(token)
    
    # 3. Test Icebreakers (Matches route)
    # We need a valid match ID. We can try to find one or just try ID 1 (if it exists from previous tests)
    # For robustness, let's just try ID 1. If it fails with 404/403, that's expected if DB was reset or user not in match.
    # But since we just created a fresh user 'ai_tester', they definitely won't be in match 1.
    # So we should create a match for them.
    
    print("\n[Setup] Creating a match for testing icebreakers...")
    # Create another user
    token_b = signup_and_get_token("ai_partner@test.com", "password123")
    
    # Get their IDs
    r_me = requests.get(f"{BASE_URL}/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    id_a = r_me.json()['user']['id']
    
    r_them = requests.get(f"{BASE_URL}/api/auth/me", headers={"Authorization": f"Bearer {token_b}"})
    id_b = r_them.json()['user']['id']
    
    # Create profiles
    requests.post(f"{BASE_URL}/api/profile/create", headers={"Authorization": f"Bearer {token}"}, json={
        "name": "AI Tester", "age": 25, "gender": "male", "looking_for": "female", "interests": ["Coding", "Robots"]
    })
    requests.post(f"{BASE_URL}/api/profile/create", headers={"Authorization": f"Bearer {token_b}"}, json={
        "name": "AI Partner", "age": 25, "gender": "female", "looking_for": "male", "interests": ["Art", "Painting"]
    })
    
    # Like each other
    requests.post(f"{BASE_URL}/api/matches/action", headers={"Authorization": f"Bearer {token}"}, json={"target_user_id": id_b, "action": "like"})
    r_match = requests.post(f"{BASE_URL}/api/matches/action", headers={"Authorization": f"Bearer {token_b}"}, json={"target_user_id": id_a, "action": "like"})
    
    match_data = r_match.json().get('match')
    if match_data:
        match_id = match_data.get('id') or match_data.get('match_id')
        test_icebreakers(token, match_id)
    else:
        print("❌ Could not create match for testing icebreakers")

if __name__ == "__main__":
    main()
