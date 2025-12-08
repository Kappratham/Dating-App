"""
Create multiple test users quickly
"""
import sys
from pathlib import Path

backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

from models.user import User
from models.profile import Profile

users_data = [
    ("sarah@test.com", "Sarah", 28, "female", "male", "Coffee lover and hiker"),
    ("alex@test.com", "Alex", 29, "male", "female", "Developer and musician"),
    ("emma@test.com", "Emma", 26, "female", "male", "Artist and yoga instructor"),
    ("mike@test.com", "Mike", 30, "male", "female", "Entrepreneur and fitness enthusiast"),
]

for email, name, age, gender, looking_for, bio in users_data:
    user = User.create(email, "password123")
    if user:
        profile = Profile.create(user.id, {
            "name": name,
            "age": age,
            "gender": gender,
            "looking_for": looking_for,
            "bio": bio,
            "location": "San Francisco, CA",
            "interests": ["Coffee", "Hiking", "Travel"],
            "photos": []
        })
        if profile:
            print(f"✅ Created {name} ({email})")
        else:
            print(f"⚠️ Profile exists for {name}")
    else:
        print(f"⚠️ User exists: {email}")

print("\n✅ Done! Login with any email and password123")
