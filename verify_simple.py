"""
Verify Matching Algorithm - Simple Version
"""
import sys
from pathlib import Path

backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

from models.user import User
from models.profile import Profile
from services.matching_service import MatchingService
from models.database import get_db

print("\n" + "="*70)
print("MATCHING ALGORITHM VERIFICATION")
print("="*70 + "\n")

# Get test user
test_user = User.get_by_email("test@example.com")
if not test_user:
    print("ERROR: test@example.com not found")
    sys.exit(1)

print(f"Testing matches for: test@example.com (User ID: {test_user.id})")

# Get profile
profile = Profile.get_by_user_id(test_user.id)
if not profile:
    print("ERROR: No profile found")
    sys.exit(1)

print(f"Profile: {profile.name}, {profile.age}, {profile.gender} looking for {profile.looking_for}")
print(f"Profile completed: {profile.profile_completed} ({profile.completion_percentage}%)")

# Check other profiles
print("\nChecking other completed profiles in database...")
with get_db() as conn:
    others = conn.execute("""
        SELECT user_id, name, age, gender, looking_for, profile_completed
        FROM profiles
        WHERE user_id != ? 
        ORDER BY user_id
    """, (test_user.id,)).fetchall()
    
    print(f"Found {len(others)} other profiles:")
    completed = [p for p in others if p['profile_completed']]
    print(f"  - {len(completed)} completed profiles")
    print(f"  - {len(others) - len(completed)} incomplete profiles")
    
    print("\nCompleted profiles:")
    for p in completed[:10]:
        print(f"  User {p['user_id']}: {p['name']}, {p['age']}, {p['gender']} -> {p['looking_for']}")

# Test matching algorithm
print("\n" + "-"*70)
print("Running matching algorithm...")
print("-"*70)

service = MatchingService()
matches = service.find_potential_matches(test_user.id, limit=10)

print(f"\nResult: Found {len(matches)} potential matches\n")

if matches:
    for i, match in enumerate(matches, 1):
        mp = match['profile']
        score = match['score']
        already = match['already_matched']
        status = "[Already matched]" if already else "[New]"
        print(f"{i}. {mp['name']}, {mp['age']} - {int(score*100)}% compatible {status}")
else:
    print("No matches found. Debugging...")
    
    # Check gender compatibility
    print("\nGender compatibility check:")
    my_looking = profile.looking_for
    my_gender = profile.gender
    
    for p in completed[:5]:
        their_gender = p['gender']
        their_looking = p['looking_for']
        
        check1 = (my_looking == their_gender or my_looking == 'everyone')
        check2 = (their_looking == my_gender or their_looking == 'everyone')
        
        compat = "YES" if (check1 and check2) else "NO"
        print(f"  {p['name']}: {compat}")
        if not check1:
            print(f"    - I want {my_looking}, they are {their_gender}")
        if not check2:
            print(f"    - They want {their_looking}, I am {my_gender}")

# Check existing matches
print("\n" + "-"*70)
print("Existing matches in database...")
print("-"*70)

with get_db() as conn:
    existing = conn.execute("""
        SELECT m.id, m.user1_id, m.user2_id, m.status, m.compatibility_score,
               p1.name as name1, p2.name as name2
        FROM matches m
        JOIN profiles p1 ON m.user1_id = p1.user_id
        JOIN profiles p2 ON m.user2_id = p2.user_id
        ORDER BY m.created_at DESC
        LIMIT 10
    """).fetchall()
    
    if existing:
        print(f"\nFound {len(existing)} existing matches:")
        for m in existing:
            print(f"  Match {m['id']}: {m['name1']} <-> {m['name2']}")
            print(f"    Status: {m['status']}, Score: {int(m['compatibility_score']*100)}%")
    else:
        print("\nNo existing matches in database")

print("\n" + "="*70)
print("VERIFICATION COMPLETE")
print("="*70 + "\n")
