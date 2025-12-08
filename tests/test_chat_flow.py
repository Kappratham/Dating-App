"""
Test Chat Flow:
1. Signs up two users (A & B)
2. Creates profiles for both
3. Makes them both like each other -> Match
4. Sends a chat message
5. Reads the conversation back
"""

import requests
import time
import sys

BASE_URL = "http://localhost:5000"

def signup_and_get_user(email, password, name):
    print(f"\n[Signup] {email}")
    # 1. Signup
    r = requests.post(f"{BASE_URL}/api/auth/signup", json={
        "email": email, "password": password
    })
    
    token = None
    user = None
    
    if r.status_code == 201:
        data = r.json()
        token = data['token']
        user = data['user']
    elif r.status_code == 409:
        print(" User exists, logging in...")
        r = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": email, "password": password
        })
        if r.status_code == 200:
            data = r.json()
            token = data['token']
            user = data['user']
    
    if not token:
        print(f"❌ Failed to auth {email}: {r.text}")
        sys.exit(1)
        
    # 2. Create/Update Profile
    print(f" [Profile] Ensuring profile for {name}...")
    profile_data = {
        "name": name,
        "age": 25,
        "gender": "male",
        "looking_for": "female", # Simplified for matching
        "location": "Test City",
        "bio": f"I am {name}",
        "occupation": "Tester",
        "education": "PhD",
        "interests": ["Testing"]
    }
    
    # Try create
    r = requests.post(
        f"{BASE_URL}/api/profile/create",
        headers={"Authorization": f"Bearer {token}"},
        json=profile_data
    )
    if r.status_code not in [200, 201, 409]: # 409 means already exists
        print(f"❌ Failed to create profile: {r.text}")
    
    return token, user

def like_user(token, target_user_id):
    print(f" [Action] Liking user {target_user_id}...")
    r = requests.post(
        f"{BASE_URL}/api/matches/action",
        headers={"Authorization": f"Bearer {token}"},
        json={"target_user_id": target_user_id, "action": "like"}
    )
    print(f"  Status: {r.status_code}, Response: {r.json()}")
    return r.json()

def send_message(token, match_id, content):
    print(f"\n[Chat] Sending message to match {match_id}...")
    r = requests.post(
        f"{BASE_URL}/api/chat/send",
        headers={"Authorization": f"Bearer {token}"},
        json={"match_id": match_id, "message": content}
    )
    print(f"  Status: {r.status_code}, Response: {r.json()}")
    return r.json()

def get_thread(token, match_id):
    print(f"\n[Chat] Reading thread {match_id}...")
    r = requests.get(
        f"{BASE_URL}/api/chat/thread/{match_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    print(f"  Status: {r.status_code}")
    data = r.json()
    # print(f"  Messages: {data}")
    return data

def main():
    print("="*60)
    print("TEST: CHAT FLOW")
    print("="*60)
    
    # Check health
    try:
        requests.get(f"{BASE_URL}/api/health")
    except:
        print("❌ Server not running. Please run 'python start_server.py'")
        return

    suffix = str(int(time.time()))
    email_a = f"chat_a_{suffix}@test.com"
    email_b = f"chat_b_{suffix}@test.com"
    passw = "password123"
    
    # 1. Setup Users
    token_a, user_a = signup_and_get_user(email_a, passw, "Chatter A")
    token_b, user_b = signup_and_get_user(email_b, passw, "Chatter B")
    
    print(f"\nUser A ID: {user_a['id']}")
    print(f"User B ID: {user_b['id']}")
    
    # 2. Match Them
    print("\n--- MATCHING PHASE ---")
    # A likes B
    res_a = like_user(token_a, user_b['id'])
    
    # B likes A (Should trigger match)
    res_b = like_user(token_b, user_a['id'])
    
    match_info = res_b.get('match')
    if not match_info:
        print("❌ Expected a match object in response, but got None!")
        # Try to fetch matches manually if not returned
        print("  Fetching matches for B manually...")
        r = requests.get(f"{BASE_URL}/api/matches/daily", headers={"Authorization": f"Bearer {token_b}"})
        # This endpoint might not show 'matches' list, but 'daily' candidates. 
        # We need the /api/chat/conversations or similar to find the match_id if not returned.
        # Let's try /api/chat/conversations
        r = requests.get(f"{BASE_URL}/api/chat/conversations", headers={"Authorization": f"Bearer {token_b}"})
        convs = r.json().get('conversations', [])
        if convs:
            match_info = convs[0]
            print(f"  Found match in conversations: {match_info['match_id']}")
        else:
            print("❌ Still no match found. Aborting.")
            return

    match_id = match_info.get('match_id') or match_info.get('id')
    print(f"✅ Match Created! Match ID: {match_id}")
    
    # 3. Chat Phase
    print("\n--- CHAT PHASE ---")
    msg_content = f"Hello from A at {time.time()}"
    
    # A sends message
    send_message(token_a, match_id, msg_content)
    
    # B reads thread
    thread = get_thread(token_b, match_id)
    messages = thread.get('messages', [])
    
    found = False
    for m in messages:
        if m.get('message') == msg_content:
            found = True
            print(f"✅ Message found in B's inbox: '{m['message']}'")
            break
            
    if not found:
        print("❌ Message NOT found in B's inbox!")
        print("Messages retrieved:", messages)
    else:
        print("\n✅ TEST PASSED: Chat flow working correctly.")

if __name__ == "__main__":
    main()
