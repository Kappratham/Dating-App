"""
USER MODEL
Handles all user-related database operations
"""

import bcrypt
from datetime import datetime
from typing import Optional, Dict
import sys
from pathlib import Path

# Fix import path (works from any directory)
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from models.database import get_db

# Rest of your code stays the same...
class User:
    """
    User Model - represents a user in the system
    
    This is like a blueprint for user objects
    """
    
    def __init__(self, id=None, email=None, password_hash=None, 
                 created_at=None, is_verified=False):
        self.id = id
        self.email = email
        self.password_hash = password_hash
        self.created_at = created_at
        self.is_verified = is_verified
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        Convert plain text password to hashed version
        
        Args:
            password: Plain text password like "mypassword123"
        
        Returns:
            Hashed password like "$2b$12$XYZ..."
        
        Example:
            hashed = User.hash_password("mypassword123")
        """
        # Convert password to bytes
        password_bytes = password.encode('utf-8')
        
        # Generate salt (random data to make hash unique)
        salt = bcrypt.gensalt()
        
        # Hash the password
        hashed = bcrypt.hashpw(password_bytes, salt)
        
        # Return as string
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """
        Check if password matches the hash
        
        Args:
            password: Plain text password user entered
            password_hash: Stored hash from database
        
        Returns:
            True if password is correct, False otherwise
        
        Example:
            is_correct = User.verify_password("mypassword123", stored_hash)
        """
        password_bytes = password.encode('utf-8')
        hash_bytes = password_hash.encode('utf-8')
        
        # bcrypt compares them securely
        return bcrypt.checkpw(password_bytes, hash_bytes)
    
    @staticmethod
    def create(email: str, password: str) -> Optional['User']:
        """
        Create a new user
        
        Args:
            email: User's email
            password: Plain text password (will be hashed)
        
        Returns:
            User object if successful, None if email already exists
        
        Example:
            user = User.create("sarah@example.com", "securepass123")
        """
        # Check if email already exists
        with get_db() as conn:
            existing = conn.execute(
                "SELECT id FROM users WHERE email = ?", 
                (email,)
            ).fetchone()
            
            if existing:
                print(f"❌ Email {email} already exists")
                return None
            
            # Hash the password
            password_hash = User.hash_password(password)
            
            # Insert new user
            cursor = conn.execute("""
                INSERT INTO users (email, password_hash, created_at)
                VALUES (?, ?, ?)
            """, (email, password_hash, datetime.now()))
            
            user_id = cursor.lastrowid
            
            print(f"✅ User created with ID: {user_id}")
            
            # Return User object
            return User(
                id=user_id,
                email=email,
                password_hash=password_hash,
                created_at=datetime.now()
            )
    
    @staticmethod
    def get_by_email(email: str) -> Optional['User']:
        """
        Find user by email
        
        Args:
            email: User's email address
        
        Returns:
            User object if found, None otherwise
        """
        with get_db() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()
            
            if row:
                return User(
                    id=row['id'],
                    email=row['email'],
                    password_hash=row['password_hash'],
                    created_at=row['created_at'],
                    is_verified=row['is_verified']
                )
            return None
    
    @staticmethod
    def get_by_id(user_id: int) -> Optional['User']:
        """
        Find user by ID
        
        Args:
            user_id: User's ID
        
        Returns:
            User object if found, None otherwise
        """
        with get_db() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE id = ?",
                (user_id,)
            ).fetchone()
            
            if row:
                return User(
                    id=row['id'],
                    email=row['email'],
                    password_hash=row['password_hash'],
                    created_at=row['created_at'],
                    is_verified=row['is_verified']
                )
            return None
    
    def to_dict(self) -> Dict:
        """
        Convert User object to dictionary (for JSON responses)
        
        Returns:
            Dictionary with user data (WITHOUT password hash)
        """
        return {
            'id': self.id,
            'email': self.email,
            'created_at': str(self.created_at),
            'is_verified': self.is_verified
        }

# Test the User model
if __name__ == '__main__':
    print("\n" + "="*50)
    print("Testing User Model")
    print("="*50 + "\n")
    
    # Test 1: Create user
    print("Test 1: Creating user...")
    user = User.create("pratham@dailymatch.com", "mypassword123")
    if user:
        print(f"✅ Created: {user.email}")
    
    # Test 2: Try to create duplicate
    print("\nTest 2: Trying to create duplicate...")
    duplicate = User.create("pratham@dailymatch.com", "anotherpass")
    
    # Test 3: Find user by email
    print("\nTest 3: Finding user by email...")
    found_user = User.get_by_email("pratham@dailymatch.com")
    if found_user:
        print(f"✅ Found: {found_user.email}")
    
    # Test 4: Verify correct password
    print("\nTest 4: Verifying correct password...")
    is_correct = User.verify_password("mypassword123", found_user.password_hash)
    print(f"{'✅' if is_correct else '❌'} Password correct: {is_correct}")
    
    # Test 5: Verify wrong password
    print("\nTest 5: Verifying wrong password...")
    is_wrong = User.verify_password("wrongpassword", found_user.password_hash)
    print(f"{'✅' if not is_wrong else '❌'} Password wrong: {not is_wrong}")
    
    # Test 6: Convert to dict
    print("\nTest 6: Converting to dict...")
    user_dict = found_user.to_dict()
    print(f"✅ User dict: {user_dict}")
    
    print("\n" + "="*50 + "\n")