"""
Verify Matching Algorithm
Tests if the matching service is finding compatible profiles
"""
import sys
from pathlib import Path

backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

from models.user import User
from models.profile import Profile
from services.matching_service import MatchingService
from models.match import Match
import json

print("\n" + "="*70)
print("🔍 MATCHING ALGORITHM VERIFICATION")
print("="*70 + "\n")

# Get all users
print("📋 Step 1: Checking all users in database...")
print("-" * 70)

from models.database import get_db

with get_db() as conn:
    users = conn.execute("SELECT id, email FROM users ORDER BY id").fetchall()
    print(f"Found {len(users)} users:\n")
    for user in users:
        print(f"  User ID {user['id']}: {user['email']}")

print("\n" + "-" * 70)
print("📋 Step 2: Checking all profiles...")
print("-" * 70)

with get_db() as conn:
    profiles = conn.execute("""
        SELECT user_id, name, age, gender, looking_for, profile_completed 
        FROM profiles 
        ORDER BY user_id
    """).fetchall()
    
    print(f"Found {len(profiles)} profiles:\n")
    for p in profiles:
        status = "✅ Complete" if p['profile_completed'] else "⚠️ Incomplete"
        print(f"  User {p['user_id']}: {p['name']}, {p['age']}, {p['gender']} → {p['looking_for']} {status}")

print("\n" + "-" * 70)
print("🔍 Step 3: Testing matching algorithm for each user...")
print("-" * 70 + "\n")

service = MatchingService()

for user in users:
    user_id = user['id']
    email = user['email']
    
    # Get user's profile
    profile = Profile.get_by_user_id(user_id)
    if not profile:
        print(f"❌ User {user_id} ({email}): No profile found")
        continue
    
    print(f"\n👤 User {user_id}: {profile.name} ({email})")
    print(f"   Profile: {profile.age}yo {profile.gender} looking for {profile.looking_for}")
    print(f"   Completed: {profile.profile_completed} ({profile.completion_percentage}%)")
    
    # Find potential matches
    matches = service.find_potential_matches(user_id, limit=10)
    
    if not matches:
        print(f"   ⚠️  No matches found!")
        
        # Debug: Check why no matches
        print(f"\n   🔍 Debugging why no matches...")
        
        # Check if there are any other completed profiles
        with get_db() as conn:
            other_profiles = conn.execute("""
                SELECT user_id, name, age, gender, looking_for, profile_completed
                FROM profiles
                WHERE user_id != ? AND profile_completed = 1
            """, (user_id,)).fetchall()
            
            print(f"   Found {len(other_profiles)} other completed profiles:")
            for op in other_profiles:
                # Check gender compatibility
                my_looking = profile.looking_for
                their_gender = op['gender']
                their_looking = op['looking_for']
                my_gender = profile.gender
                
                compatible_1 = (my_looking == their_gender or my_looking == 'everyone')
                compatible_2 = (their_looking == my_gender or their_looking == 'everyone')
                
                compat_str = "✅" if (compatible_1 and compatible_2) else "❌"
                
                print(f"     {compat_str} {op['name']}: {op['gender']} looking for {op['looking_for']}")
                if not compatible_1:
                    print(f"        ⚠️ I'm looking for {my_looking}, they are {their_gender}")
                if not compatible_2:
                    print(f"        ⚠️ They're looking for {their_looking}, I am {my_gender}")
    else:
        print(f"   ✅ Found {len(matches)} potential matches:")
        for i, match in enumerate(matches[:5], 1):
            match_profile = match['profile']
            score = match['score']
            already_matched = match['already_matched']
            status = "🔒 Already matched" if already_matched else "🆕 New"
            
            print(f"     {i}. {match_profile['name']}, {match_profile['age']} - Score: {score*100:.0f}% {status}")

print("\n" + "-" * 70)
print("📊 Step 4: Checking existing matches in database...")
print("-" * 70)

with get_db() as conn:
    existing_matches = conn.execute("""
        SELECT m.id, m.user1_id, m.user2_id, m.status, m.compatibility_score,
               p1.name as user1_name, p2.name as user2_name
        FROM matches m
        JOIN profiles p1 ON m.user1_id = p1.user_id
        JOIN profiles p2 ON m.user2_id = p2.user_id
        ORDER BY m.created_at DESC
        LIMIT 20
    """).fetchall()
    
    if existing_matches:
        print(f"\nFound {len(existing_matches)} existing matches:\n")
        for m in existing_matches:
            print(f"  Match {m['id']}: {m['user1_name']} ↔ {m['user2_name']}")
            print(f"    Status: {m['status']}, Score: {m['compatibility_score']*100:.0f}%")
    else:
        print("\n⚠️  No existing matches in database")

print("\n" + "="*70)
print("✅ VERIFICATION COMPLETE")
print("="*70 + "\n")

# Summary
print("📝 SUMMARY:")
print(f"  • Total users: {len(users)}")
print(f"  • Total profiles: {len(profiles)}")
completed_profiles = sum(1 for p in profiles if p['profile_completed'])
print(f"  • Completed profiles: {completed_profiles}")
print(f"  • Existing matches: {len(existing_matches) if existing_matches else 0}")
print()
