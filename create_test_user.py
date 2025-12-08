"""
Simple Test Data Creator
"""
import sys
from pathlib import Path

backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

from models.user import User
from models.profile import Profile

# Create test user
print("Creating test user...")
user = User.create("test@example.com", "password123")

if user:
    print(f"✅ User created: {user.email} (ID: {user.id})")
    
    # Create profile
    profile_data = {
        "name": "Test User",
        "age": 28,
        "gender": "female",
        "looking_for": "male",
        "bio": "This is a test profile for integration testing",
        "location": "San Francisco, CA",
        "occupation": "Software Engineer",
        "interests": ["Coffee", "Hiking", "Reading"],
        "photos": []
    }
    
    profile = Profile.create(user.id, profile_data)
    if profile:
        print(f"✅ Profile created: {profile.name}")
        print(f"   Completion: {profile.completion_percentage}%")
    else:
        print("⚠️ Profile already exists or failed")
else:
    print("⚠️ User already exists")

print("\n✅ Test data ready!")
print("Login credentials:")
print("  Email: test@example.com")
print("  Password: password123")
