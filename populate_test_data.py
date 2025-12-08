"""
Populate Test Data
Creates sample users and profiles for testing the dating app
"""

import sys
from pathlib import Path

backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

from models.user import User
from models.profile import Profile
from models.database import init_db

def create_test_users():
    """Create test users with complete profiles"""
    
    print("\n" + "="*60)
    print("🧪 Creating Test Data for DailyMatch")
    print("="*60 + "\n")
    
    # Initialize database
    print("Initializing database...")
    init_db()
    print("✅ Database ready\n")
    
    # Test users data
    test_users = [
        {
            "email": "sarah@example.com",
            "password": "password123",
            "profile": {
                "name": "Sarah",
                "age": 28,
                "gender": "female",
                "looking_for": "male",
                "bio": "Coffee enthusiast ☕, weekend hiker 🥾, and bookworm 📚. Looking for someone genuine who values growth and adventure.",
                "location": "San Francisco, CA",
                "occupation": "Software Engineer",
                "education": "BS Computer Science",
                "height": 165,
                "prompt1_question": "A perfect Sunday for me is...",
                "prompt1_answer": "Farmers market in the morning, brunch with friends, then reading in the park",
                "prompt2_question": "I'm looking for someone who...",
                "prompt2_answer": "Can laugh at themselves and loves trying new food",
                "prompt3_question": "My ideal date would be...",
                "prompt3_answer": "Exploring a new neighborhood and finding a hidden gem restaurant",
                "interests": ["Coffee", "Hiking", "Reading", "Photography", "Travel", "Cooking"],
                "dealbreakers": ["Smoking", "No ambition"],
                "photos": []
            }
        },
        {
            "email": "alex@example.com",
            "password": "password123",
            "profile": {
                "name": "Alex",
                "age": 29,
                "gender": "male",
                "looking_for": "female",
                "bio": "Software developer by day, musician by night 🎸. Love outdoor adventures and deep conversations over coffee.",
                "location": "San Francisco, CA",
                "occupation": "Software Developer",
                "education": "MS Computer Science",
                "height": 178,
                "prompt1_question": "A perfect Sunday for me is...",
                "prompt1_answer": "Morning run, jamming with my band, then exploring new coffee shops",
                "prompt2_question": "I'm looking for someone who...",
                "prompt2_answer": "Is passionate about their interests and loves spontaneous adventures",
                "prompt3_question": "My ideal date would be...",
                "prompt3_answer": "Live music venue followed by late-night tacos",
                "interests": ["Music", "Hiking", "Coffee", "Coding", "Travel", "Photography"],
                "dealbreakers": ["Drama", "Negativity"],
                "photos": []
            }
        },
        {
            "email": "emma@example.com",
            "password": "password123",
            "profile": {
                "name": "Emma",
                "age": 26,
                "gender": "female",
                "looking_for": "male",
                "bio": "Artist 🎨 and yoga instructor 🧘‍♀️. Seeking someone who appreciates creativity and quiet mornings.",
                "location": "Oakland, CA",
                "occupation": "Yoga Instructor & Artist",
                "education": "BFA Fine Arts",
                "height": 168,
                "prompt1_question": "A perfect Sunday for me is...",
                "prompt1_answer": "Sunrise yoga, painting in my studio, farmers market for fresh ingredients",
                "prompt2_question": "I'm looking for someone who...",
                "prompt2_answer": "Values mindfulness and isn't afraid to be vulnerable",
                "prompt3_question": "My ideal date would be...",
                "prompt3_answer": "Art gallery opening followed by a cozy dinner",
                "interests": ["Art", "Yoga", "Meditation", "Cooking", "Nature", "Music"],
                "dealbreakers": ["Closed-minded", "Materialistic"],
                "photos": []
            }
        },
        {
            "email": "mike@example.com",
            "password": "password123",
            "profile": {
                "name": "Mike",
                "age": 30,
                "gender": "male",
                "looking_for": "female",
                "bio": "Entrepreneur and fitness enthusiast 💪. Building my startup while staying active. Love trying new restaurants!",
                "location": "San Francisco, CA",
                "occupation": "Startup Founder",
                "education": "MBA",
                "height": 183,
                "prompt1_question": "A perfect Sunday for me is...",
                "prompt1_answer": "Morning workout, brunch, working on my startup, then exploring the city",
                "prompt2_question": "I'm looking for someone who...",
                "prompt2_answer": "Is ambitious, health-conscious, and loves good food",
                "prompt3_question": "My ideal date would be...",
                "prompt3_answer": "Trying a new restaurant followed by a walk along the waterfront",
                "interests": ["Fitness", "Entrepreneurship", "Food", "Travel", "Reading", "Hiking"],
                "dealbreakers": ["Laziness", "No goals"],
                "photos": []
            }
        },
        {
            "email": "lisa@example.com",
            "password": "password123",
            "profile": {
                "name": "Lisa",
                "age": 27,
                "gender": "female",
                "looking_for": "male",
                "bio": "Marketing manager who loves adventure travel ✈️ and trying new cuisines 🍜. Always planning my next trip!",
                "location": "San Jose, CA",
                "occupation": "Marketing Manager",
                "education": "BA Marketing",
                "height": 170,
                "prompt1_question": "A perfect Sunday for me is...",
                "prompt1_answer": "Planning my next trip, trying a new recipe, video call with friends abroad",
                "prompt2_question": "I'm looking for someone who...",
                "prompt2_answer": "Has a valid passport and isn't afraid of trying street food",
                "prompt3_question": "My ideal date would be...",
                "prompt3_answer": "Cooking a meal from a country we both want to visit",
                "interests": ["Travel", "Cooking", "Photography", "Languages", "Food", "Culture"],
                "dealbreakers": ["Homebody", "Picky eater"],
                "photos": []
            }
        },
        {
            "email": "david@example.com",
            "password": "password123",
            "profile": {
                "name": "David",
                "age": 31,
                "gender": "male",
                "looking_for": "female",
                "bio": "Data scientist and amateur chef 👨‍🍳. Love analyzing data and creating new recipes. Seeking intellectual connection.",
                "location": "Berkeley, CA",
                "occupation": "Data Scientist",
                "education": "PhD Statistics",
                "height": 175,
                "prompt1_question": "A perfect Sunday for me is...",
                "prompt1_answer": "Farmers market, experimenting with new recipes, reading research papers",
                "prompt2_question": "I'm looking for someone who...",
                "prompt2_answer": "Loves deep conversations and appreciates good food",
                "prompt3_question": "My ideal date would be...",
                "prompt3_answer": "Cooking together and discussing our favorite books",
                "interests": ["Cooking", "Data Science", "Reading", "Wine", "Hiking", "Chess"],
                "dealbreakers": ["Anti-intellectual", "Impatient"],
                "photos": []
            }
        }
    ]
    
    created_users = []
    
    for user_data in test_users:
        print(f"Creating user: {user_data['email']}")
        
        # Create user
        user = User.create(
            email=user_data['email'],
            password=user_data['password']
        )
        
        if user:
            print(f"  ✅ User created (ID: {user.id})")
            
            # Create profile
            profile = Profile.create(
                user_id=user.id,
                profile_data=user_data['profile']
            )
            
            if profile:
                print(f"  ✅ Profile created (Completion: {profile.completion_percentage}%)")
                created_users.append({
                    'user': user,
                    'profile': profile,
                    'email': user_data['email']
                })
            else:
                print(f"  ⚠️  Profile creation failed")
        else:
            print(f"  ⚠️  User already exists or creation failed")
        
        print()
    
    print("="*60)
    print(f"✅ Created {len(created_users)} test users with profiles")
    print("="*60 + "\n")
    
    # Display login credentials
    print("📋 Test User Credentials:")
    print("-" * 60)
    for user_info in created_users:
        profile = user_info['profile']
        print(f"Email: {user_info['email']}")
        print(f"Password: password123")
        print(f"Profile: {profile.name}, {profile.age} - {profile.occupation}")
        print(f"Completion: {profile.completion_percentage}%")
        print("-" * 60)
    
    print("\n🚀 You can now:")
    print("1. Open http://localhost:5000/login.html")
    print("2. Login with any of the above credentials")
    print("3. View your daily matches at http://localhost:5000/app.html")
    print("\n")
    
    return created_users


if __name__ == "__main__":
    create_test_users()
