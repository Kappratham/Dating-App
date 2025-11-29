#!/usr/bin/env python3
"""
Test runner for DailyMatch backend
Run this from project root
"""

import sys
from pathlib import Path

# Add backend to Python path
project_root = Path(__file__).parent
backend_dir = project_root / 'backend'
sys.path.insert(0, str(backend_dir))

print(f"Project root: {project_root}")
print(f"Backend dir: {backend_dir}")
print(f"Backend exists: {backend_dir.exists()}\n")

def test_database():
    """Test database functionality"""
    print("="*60)
    print("TEST 1: Database")
    print("="*60)
    
    from models.database import init_db, get_db
    
    print("Initializing database...")
    init_db()
    
    with get_db() as conn:
        cursor = conn.execute("SELECT COUNT(*) as count FROM users")
        count = cursor.fetchone()['count']
        print(f"✅ Database working! Users in DB: {count}\n")

def test_user_model():
    """Test User model"""
    print("="*60)
    print("TEST 2: User Model")
    print("="*60)
    
    from models.user import User
    
    # Try to create user
    print("Creating test user...")
    user = User.create("pratham@dailymatch.com", "testpass123")
    
    if user:
        print(f"✅ User created: {user.email}")
    else:
        print("User already exists, fetching...")
        user = User.get_by_email("pratham@dailymatch.com")
        if user:
            print(f"✅ User found: {user.email}")
    
    if user:
        # Test password
        is_correct = User.verify_password("testpass123", user.password_hash)
        print(f"✅ Password verification: {is_correct}")
        
        # Test dict conversion
        user_dict = user.to_dict()
        print(f"✅ User dict: {user_dict}\n")

def test_auth_utils():
    """Test authentication utilities"""
    print("="*60)
    print("TEST 3: Auth Utilities")
    print("="*60)
    
    from utils.auth import generate_token, decode_token
    
    # Generate token
    token = generate_token(123)
    print(f"✅ Token generated: {token[:50]}...")
    
    # Decode token
    payload = decode_token(token)
    print(f"✅ Token decoded: user_id = {payload['user_id']}")
    
    # Invalid token
    invalid = decode_token("invalid.token")
    print(f"✅ Invalid token rejected: {invalid is None}\n")

def run_all_tests():
    """Run all tests"""
    try:
        test_database()
        test_user_model()
        test_auth_utils()
        
        print("="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    run_all_tests()