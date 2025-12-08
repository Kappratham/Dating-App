import requests
import json
from pathlib import Path

BASE_URL = "http://localhost:5000"

# 1. Sign up a new user (so we have a token)
email = f"photo_test_{Path('.').resolve().name}@test.com"
password = "password123"

print("Signing up user...")
resp = requests.post(
    f"{BASE_URL}/api/auth/signup",
    json={"email": email, "password": password}
)
data = resp.json()
print("Signup response:", data)

token = data.get("token")
if not token:
    print("No token in signup response; maybe user exists. Trying login...")
    resp = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": email, "password": password}
    )
    data = resp.json()
    token = data.get("token")

if not token:
    print("Could not obtain token, aborting.")
    exit(1)

print("Got token:", token[:40], "...")

# 2. Make sure profile exists (minimal profile)
print("Creating profile...")
profile_payload = {
    "name": "Photo Tester",
    "age": 25,
    "gender": "male",
    "looking_for": "female",
    "location": "Test City",
    "bio": "Testing photo upload.",
    "interests": ["Testing", "Photos"]
}
resp = requests.post(
    f"{BASE_URL}/api/profile/create",
    headers={"Authorization": f"Bearer {token}"},
    json=profile_payload
)
print("Profile create status:", resp.status_code, resp.text)

# 3. Upload a photo (put a real image file named test.jpg next to this script)
img_path = Path("test.jpg")
if not img_path.exists():
    print("Please put a 'test.jpg' file in the project root and run again.")
    exit(1)

print("Uploading photo...")
with open(img_path, "rb") as f:
    files = {"file": ("test.jpg", f, "image/jpeg")}
    resp = requests.post(
        f"{BASE_URL}/api/profile/photos/upload",
        headers={"Authorization": f"Bearer {token}"},
        files=files
    )

print("Upload response:", resp.status_code, resp.text)