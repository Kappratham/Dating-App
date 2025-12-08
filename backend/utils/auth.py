"""
AUTHENTICATION UTILITIES
JWT token generation and validation
"""

import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict
from functools import wraps
from flask import request, jsonify

# Secret key for signing tokens (change this in production!)
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 24

def generate_token(user_id: int) -> str:
    """
    Generate JWT token for user
    
    Args:
        user_id: User's ID
    
    Returns:
        JWT token string
    """
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=TOKEN_EXPIRE_HOURS),
        'iat': datetime.utcnow()
    }
    
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token

def decode_token(token: str) -> Optional[Dict]:
    """
    Decode and validate JWT token
    
    Args:
        token: JWT token string
    
    Returns:
        Decoded payload if valid, None otherwise
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    
    except jwt.ExpiredSignatureError:
        print("❌ Token expired")
        return None
    
    except jwt.InvalidTokenError:
        print("❌ Invalid token")
        return None

def login_required(f):
    """
    Decorator to protect routes (require authentication)
    
    Usage:
        @app.route('/api/protected')
        @login_required
        def protected_route():
            return "You're logged in!"
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return jsonify({'error': 'No authorization header'}), 401
        
        try:
            token = auth_header.split(' ')[1]
        except IndexError:
            return jsonify({'error': 'Invalid authorization header'}), 401
        
        payload = decode_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        request.user_id = payload['user_id']
        
        return f(*args, **kwargs)
    
    return decorated_function

# Test code - only runs when file is executed directly
if __name__ == '__main__':
    print("\n" + "="*50)
    print("Testing Auth Utilities")
    print("="*50 + "\n")
    
    # Test 1: Generate token
    print("Test 1: Generating token...")
    user_id = 123
    token = generate_token(user_id)
    print(f"✅ Generated token: {token[:50]}...")
    
    # Test 2: Decode valid token
    print("\nTest 2: Decoding valid token...")
    payload = decode_token(token)
    if payload:
        print(f"✅ Decoded payload: {payload}")
        print(f"   User ID: {payload['user_id']}")
    
    # Test 3: Decode invalid token
    print("\nTest 3: Decoding invalid token...")
    invalid_payload = decode_token("invalid.token.here")
    print(f"{'✅' if not invalid_payload else '❌'} Invalid token rejected")
    
    # Test 4: Expired token
    print("\nTest 4: Creating expired token...")
    expired_payload = {
        'user_id': 123,
        'exp': datetime.utcnow() - timedelta(hours=1),
        'iat': datetime.utcnow()
    }
    expired_token = jwt.encode(expired_payload, SECRET_KEY, algorithm=ALGORITHM)
    decoded = decode_token(expired_token)
    print(f"{'✅' if not decoded else '❌'} Expired token rejected")
    
    print("\n" + "="*50 + "\n")