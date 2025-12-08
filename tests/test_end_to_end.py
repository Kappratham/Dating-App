"""
End-to-end test for DailyMatch backend:

1. Signup User A and User B
2. Login both
3. Create profiles for both
4. Fetch daily matches for A
"""

import requests
from pathlib import Path
import time

BASE_URL = "http://localhost:5000"


def signup(email, password):
    print(f"\n[Signup] {email}")
    r = requests.post(
        f"{BASE_URL}/api/auth/signup",
        json={"email": email, "password": password}
    )
    data = r.json()
    print(" Status:", r.status_code, data)
    token = data.get("token")
    if not token and r.status_code == 409:
        # user already exists → login
        print(" User exists, logging in...")
        token = login(email, password)
    return token


def login(email, password):
    print(f"\n[Login] {email}")
    r = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": email, "password": password}
    )
    data = r.json()
    print(" Status:", r.status_code, data)
    return data.get("token")


def create_profile(token, profile_data):
    print("\n[Create Profile]")
    r = requests.post(
        f"{BASE_URL}/api/profile/create",
        headers={"Authorization": f"Bearer {token}"},
        json=profile_data
    )
    print(" Status:", r.status_code)
    print(" Raw body:", r.text)
    try:
        print(" JSON:", r.json())
    except Exception as e:
        print(" JSON parse error:", e)
        
def get_my_profile(token):
    print("\n[Get My Profile]")
    r = requests.get(
        f"{BASE_URL}/api/profile/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    print(" Status:", r.status_code)
    print(" Body:", r.json())


def get_daily_matches(token, limit=10):
    print("\n[Daily Matches]")
    r = requests.get(
        f"{BASE_URL}/api/matches/daily",
        headers={"Authorization": f"Bearer {token}"},
        params={"limit": limit}
    )
    print(" Status:", r.status_code)
    data = r.json()
    print(" Body:", data)
    return data


def main():
    # 1. Check health first
    print("[Health Check]")
    try:
        h = requests.get(f"{BASE_URL}/api/health")
        print(" Status:", h.status_code, h.json())
    except Exception as e:
        print(" ❌ Cannot reach server. Make sure python backend/app.py is running.")
        return

    # Unique suffix so emails don’t clash
    suffix = str(int(time.time()))
    email_a = f"userA_{suffix}@test.com"
    email_b = f"userB_{suffix}@test.com"
    password = "password123"

    # 2. Signup / login
    token_a = signup(email_a, password)
    token_b = signup(email_b, password)

    if not token_a or not token_b:
        print("❌ Could not obtain tokens for both users, aborting.")
        return

    # 3. Create profiles
    profile_a = {
        "name": "User A",
        "age": 25,
        "gender": "male",
        "looking_for": "female",
        "location": "Test City",
        "bio": "I am A. I like music and coffee.",
        "occupation": "Engineer",
        "education": "BS",
        "interests": ["Music", "Coffee", "Gaming"]
    }

    profile_b = {
        "name": "User B",
        "age": 24,
        "gender": "female",
        "looking_for": "male",
        "location": "Test City",
        "bio": "I am B. I like music and reading.",
        "occupation": "Designer",
        "education": "BA",
        "interests": ["Music", "Coffee", "Reading"]
    }

    create_profile(token_a, profile_a)
    create_profile(token_b, profile_b)

    # 4. Fetch profiles back (sanity)
    get_my_profile(token_a)
    get_my_profile(token_b)

    # 5. Get daily matches for A
    matches_a = get_daily_matches(token_a, limit=5)
    print("\n[Summary] Daily matches for A:")
    for m in matches_a.get("matches", []):
        print(f" - {m['profile']['name']} (score={m['score']})")


if __name__ == "__main__":
    main()