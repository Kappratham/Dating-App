import requests

BASE_URL = "http://localhost:5000"

# Signup
r = requests.post(
    f"{BASE_URL}/api/auth/signup",
    json={"email": "profiletest2@test.com", "password": "password123"}
)
data = r.json()
token = data.get("token")
print("Signup status:", r.status_code, "token present:", bool(token))

if not token:
    # Fallback to login if user exists
    r = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": "profiletest2@test.com", "password": "password123"}
    )
    data = r.json()
    token = data.get("token")

headers = {"Authorization": f"Bearer {token}"}

profile_data = {
    "name": "Profile Test 2",
    "age": 25,
    "gender": "male",
    "looking_for": "female",
    "location": "Test City",
    "bio": "Testing profile create via Python",
    "interests": ["Music", "Coffee"]
}

r = requests.post(
    f"{BASE_URL}/api/profile/create",
    headers=headers,
    json=profile_data
)
print("Create profile status:", r.status_code)
print("Body:", r.text)