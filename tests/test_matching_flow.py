import requests
import time

BASE_URL = "http://localhost:5000"


def signup_or_login(email, password):
    print(f"\n[Signup] {email}")
    r = requests.post(f"{BASE_URL}/api/auth/signup", json={
        "email": email,
        "password": password
    })
    print(" Signup status:", r.status_code)
    try:
        data = r.json()
    except Exception:
        print(" Signup raw body:", r.text)
        data = {}

    token = data.get("token")
    user = data.get("user")

    if not token and r.status_code == 409:
        # User exists → try login
        print(" User exists, logging in...")
        r = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": email,
            "password": password
        })
        print(" Login status:", r.status_code)
        data = r.json()
        token = data.get("token")
        user = data.get("user")

    return token, user


def create_profile(token, profile_data):
    print("\n[Create Profile]")
    r = requests.post(
        f"{BASE_URL}/api/profile/create",
        headers={"Authorization": f"Bearer {token}"},
        json=profile_data
    )
    print(" Status:", r.status_code)
    print(" Body:", r.text)
    
    # If profile already exists, that’s fine; we can continue
    if r.status_code == 201:
        print("✅ Profile created")
    elif r.status_code == 409:
        print("ℹ️ Profile already exists, continuing...")
    else:
        print("❌ Unexpected error creating profile")


def get_daily_matches(token, label=""):
    print(f"\n[Daily Matches] {label}")
    r = requests.get(
        f"{BASE_URL}/api/matches/daily",
        headers={"Authorization": f"Bearer {token}"},
        params={"limit": 10}
    )
    print(" Status:", r.status_code)
    try:
        data = r.json()
    except Exception:
        print(" Raw body:", r.text)
        return None
    print(" Body:", data)
    return data


def send_action(token, target_user_id, action):
    print(f"\n[Match Action] action={action}, target_user_id={target_user_id}")
    r = requests.post(
        f"{BASE_URL}/api/matches/action",
        headers={"Authorization": f"Bearer {token}"},
        json={"target_user_id": target_user_id, "action": action}
    )
    print(" Status:", r.status_code)
    try:
        data = r.json()
    except Exception:
        print(" Raw body:", r.text)
        return None
    print(" Body:", data)
    return data


def main():
    # 0. Health check
    print("[Health Check]")
    try:
        h = requests.get(f"{BASE_URL}/api/health")
        print(" Status:", h.status_code, h.text)
    except Exception as e:
        print(" ❌ Cannot reach server:", e)
        print(" Make sure: python backend/app.py is running.")
        return

    # Use timestamp to make unique emails
    suffix = str(int(time.time()))
    email_a = f"matchA_{suffix}@test.com"
    email_b = f"matchB_{suffix}@test.com"
    password = "password123"

    # 1. Signup/login both users
    token_a, user_a = signup_or_login(email_a, password)
    token_b, user_b = signup_or_login(email_b, password)

    if not token_a or not token_b:
        print("❌ Could not get tokens for both users. Aborting.")
        return

    user_id_a = user_a["id"]
    user_id_b = user_b["id"]
    print(f"\nUser A ID: {user_id_a}, User B ID: {user_id_b}")

    # 2. Create profiles for both
    profile_a = {
        "name": "Match Tester A",
        "age": 26,
        "gender": "male",
        "looking_for": "female",
        "location": "Test City",
        "bio": "I am A. I like music and coffee.",
        "occupation": "Engineer",
        "education": "BS",
        "interests": ["Music", "Coffee", "Gaming"]
    }

    profile_b = {
        "name": "Match Tester B",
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

    # 3. Get daily matches for A (should include B)
    matches_data = get_daily_matches(token_a, label="for User A")
    if not matches_data:
        print("❌ No match data returned")
        return

    if not matches_data.get("matches"):
        print("⚠️ No matches suggested for A. Check profiles & matching logic.")
        return

    # Pick the first suggested match
    first = matches_data["matches"][0]
    suggested_profile = first["profile"]
    suggested_user_id = suggested_profile.get("id")  # careful: this is profile id, not user id

    # We stored profile.id in profile dict 'id', but we need target_user_id
    # Let's fetch B's user ID directly from earlier.
    print(f"\nAssuming target user is B with user_id={user_id_b}")

    # 4. A likes B
    send_action(token_a, target_user_id=user_id_b, action="like")

    # 5. B likes A (mutual)
    send_action(token_b, target_user_id=user_id_a, action="like")

    print("\n✅ Matching flow test completed. Check logs above for statuses.")


if __name__ == "__main__":
    main()