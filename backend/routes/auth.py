"""
AUTHENTICATION ROUTES
Handles signup, login, email verification, and password reset
"""

from flask import Blueprint, request, jsonify, current_app
from datetime import datetime, timedelta
import secrets

# Direct imports - no circular dependency
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from models.user import User
from models.database import get_db, log_activity, IS_POSTGRES
from utils.auth import generate_token, login_required
from utils.validation import validate_email, validate_password
from services.email_service import (
    send_verification_email, 
    send_password_reset_email,
    generate_verification_token,
    generate_reset_token
)

# Create Blueprint
bp = Blueprint('auth', __name__, url_prefix='/api/auth')


def get_client_ip():
    """Get client IP address"""
    if request.headers.getlist("X-Forwarded-For"):
        return request.headers.getlist("X-Forwarded-For")[0]
    return request.remote_addr


@bp.route('/signup', methods=['POST'])
def signup():
    """User signup endpoint with email verification"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    # Validate email
    valid, error_msg = validate_email(email)
    if not valid:
        return jsonify({'error': error_msg}), 400
    
    # Validate password
    valid, error_msg = validate_password(password)
    if not valid:
        return jsonify({'error': error_msg}), 400
    
    # Create user
    user = User.create(email, password)
    
    if not user:
        return jsonify({'error': 'Email already exists'}), 409
    
    # Generate verification token
    verification_token = generate_verification_token()
    expires_at = datetime.utcnow() + timedelta(hours=24)
    
    # Store verification token
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users 
                SET verification_token = ?, verification_token_expires = ?
                WHERE id = ?
            """ if not IS_POSTGRES else """
                UPDATE users 
                SET verification_token = %s, verification_token_expires = %s
                WHERE id = %s
            """, (verification_token, expires_at, user.id))
            conn.commit()
    except Exception as e:
        print(f"Error storing verification token: {e}")
    
    # Send verification email (don't fail signup if email fails)
    try:
        base_url = request.host_url.rstrip('/')
        send_verification_email(email, verification_token, base_url)
    except Exception as e:
        print(f"Failed to send verification email: {e}")
    
    # Log activity
    log_activity(
        user.id, 
        'signup', 
        get_client_ip(), 
        request.headers.get('User-Agent')
    )
    
    # Generate auth token
    token = generate_token(user.id)
    
    return jsonify({
        'message': 'User created successfully. Please check your email to verify your account.',
        'user': user.to_dict(),
        'token': token,
        'email_sent': True
    }), 201


@bp.route('/login', methods=['POST'])
def login():
    """User login endpoint"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400
    
    user = User.get_by_email(email)
    
    if not user:
        # Don't reveal whether email exists
        return jsonify({'error': 'Invalid credentials'}), 401
    
    if not User.verify_password(password, user.password_hash):
        # Log failed login attempt
        log_activity(user.id, 'failed_login', get_client_ip(), request.headers.get('User-Agent'))
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Check if account is active
    if not user.is_active:
        return jsonify({'error': 'Account is inactive. Please contact support.'}), 403
    
    # Log successful login
    log_activity(user.id, 'login', get_client_ip(), request.headers.get('User-Agent'))
    
    # Update last active
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users SET last_active = ? WHERE id = ?
            """ if not IS_POSTGRES else """
                UPDATE users SET last_active = %s WHERE id = %s
            """, (datetime.utcnow(), user.id))
            conn.commit()
    except Exception as e:
        print(f"Error updating last_active: {e}")
    
    token = generate_token(user.id)
    
    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict(),
        'token': token,
        'is_verified': user.is_verified
    }), 200


@bp.route('/verify-email', methods=['POST'])
def verify_email():
    """Verify email address using token"""
    data = request.get_json()
    token = data.get('token')
    
    if not token:
        return jsonify({'error': 'Verification token required'}), 400
    
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Find user with this token
            cursor.execute("""
                SELECT id, email, verification_token_expires, is_verified
                FROM users
                WHERE verification_token = ?
            """ if not IS_POSTGRES else """
                SELECT id, email, verification_token_expires, is_verified
                FROM users
                WHERE verification_token = %s
            """, (token,))
            
            row = cursor.fetchone()
            
            if not row:
                return jsonify({'error': 'Invalid or expired verification token'}), 400
            
            user_id = row[0] if not IS_POSTGRES else row['id']
            expires_at = row[2] if not IS_POSTGRES else row['verification_token_expires']
            is_verified = row[3] if not IS_POSTGRES else row['is_verified']
            
            # Check if already verified
            if is_verified:
                return jsonify({'message': 'Email already verified'}), 200
            
            # Check if token expired
            if isinstance(expires_at, str):
                expires_at = datetime.fromisoformat(expires_at)
            
            if datetime.utcnow() > expires_at:
                return jsonify({'error': 'Verification token has expired. Please request a new one.'}), 400
            
            # Mark as verified
            cursor.execute("""
                UPDATE users 
                SET is_verified = ?, verification_token = NULL, verification_token_expires = NULL
                WHERE id = ?
            """ if not IS_POSTGRES else """
                UPDATE users 
                SET is_verified = %s, verification_token = NULL, verification_token_expires = NULL
                WHERE id = %s
            """, (True, user_id))
            conn.commit()
            
            log_activity(user_id, 'email_verified', get_client_ip(), request.headers.get('User-Agent'))
            
            return jsonify({'message': 'Email verified successfully!'}), 200
            
    except Exception as e:
        print(f"Error verifying email: {e}")
        return jsonify({'error': 'Verification failed'}), 500


@bp.route('/resend-verification', methods=['POST'])
@login_required
def resend_verification():
    """Resend verification email"""
    user = User.get_by_id(request.user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user.is_verified:
        return jsonify({'message': 'Email already verified'}), 200
    
    # Generate new token
    verification_token = generate_verification_token()
    expires_at = datetime.utcnow() + timedelta(hours=24)
    
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users 
                SET verification_token = ?, verification_token_expires = ?
                WHERE id = ?
            """ if not IS_POSTGRES else """
                UPDATE users 
                SET verification_token = %s, verification_token_expires = %s
                WHERE id = %s
            """, (verification_token, expires_at, user.id))
            conn.commit()
        
        # Send email
        base_url = request.host_url.rstrip('/')
        send_verification_email(user.email, verification_token, base_url)
        
        return jsonify({'message': 'Verification email sent'}), 200
        
    except Exception as e:
        print(f"Error resending verification: {e}")
        return jsonify({'error': 'Failed to send verification email'}), 500


@bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Request password reset"""
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    
    if not email:
        return jsonify({'error': 'Email required'}), 400
    
    # Validate email format
    valid, _ = validate_email(email)
    if not valid:
        # Don't reveal whether email exists
        return jsonify({
            'message': 'If this email exists, you will receive a password reset link'
        }), 200
    
    user = User.get_by_email(email)
    
    if not user:
        # Don't reveal whether email exists (security best practice)
        return jsonify({
            'message': 'If this email exists, you will receive a password reset link'
        }), 200
    
    # Generate reset token
    reset_token = generate_reset_token()
    expires_at = datetime.utcnow() + timedelta(hours=1)
    
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Delete old reset tokens for this user
            cursor.execute("""
                DELETE FROM password_reset_tokens WHERE user_id = ?
            """ if not IS_POSTGRES else """
                DELETE FROM password_reset_tokens WHERE user_id = %s
            """, (user.id,))
            
            # Insert new reset token
            cursor.execute("""
                INSERT INTO password_reset_tokens (user_id, token, expires_at)
                VALUES (?, ?, ?)
            """ if not IS_POSTGRES else """
                INSERT INTO password_reset_tokens (user_id, token, expires_at)
                VALUES (%s, %s, %s)
            """, (user.id, reset_token, expires_at))
            
            conn.commit()
        
        # Send reset email
        base_url = request.host_url.rstrip('/')
        send_password_reset_email(user.email, reset_token, base_url)
        
        log_activity(user.id, 'password_reset_requested', get_client_ip(), request.headers.get('User-Agent'))
        
    except Exception as e:
        print(f"Error creating reset token: {e}")
    
    # Always return success (don't reveal if email exists)
    return jsonify({
        'message': 'If this email exists, you will receive a password reset link'
    }), 200


@bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset password using token"""
    data = request.get_json()
    token = data.get('token')
    new_password = data.get('password')
    
    if not token or not new_password:
        return jsonify({'error': 'Token and new password required'}), 400
    
    # Validate new password
    valid, error_msg = validate_password(new_password)
    if not valid:
        return jsonify({'error': error_msg}), 400
    
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Find valid reset token
            cursor.execute("""
                SELECT user_id, expires_at, used_at
                FROM password_reset_tokens
                WHERE token = ?
            """ if not IS_POSTGRES else """
                SELECT user_id, expires_at, used_at
                FROM password_reset_tokens
                WHERE token = %s
            """, (token,))
            
            row = cursor.fetchone()
            
            if not row:
                return jsonify({'error': 'Invalid or expired reset token'}), 400
            
            user_id = row[0] if not IS_POSTGRES else row['user_id']
            expires_at = row[1] if not IS_POSTGRES else row['expires_at']
            used_at = row[2] if not IS_POSTGRES else row['used_at']
            
            # Check if token already used
            if used_at:
                return jsonify({'error': 'Reset token has already been used'}), 400
            
            # Check if token expired
            if isinstance(expires_at, str):
                expires_at = datetime.fromisoformat(expires_at)
            
            if datetime.utcnow() > expires_at:
                return jsonify({'error': 'Reset token has expired. Please request a new one.'}), 400
            
            # Update password
            password_hash = User.hash_password(new_password)
            cursor.execute("""
                UPDATE users SET password_hash = ? WHERE id = ?
            """ if not IS_POSTGRES else """
                UPDATE users SET password_hash = %s WHERE id = %s
            """, (password_hash, user_id))
            
            # Mark token as used
            cursor.execute("""
                UPDATE password_reset_tokens SET used_at = ? WHERE token = ?
            """ if not IS_POSTGRES else """
                UPDATE password_reset_tokens SET used_at = %s WHERE token = %s
            """, (datetime.utcnow(), token))
            
            conn.commit()
            
            log_activity(user_id, 'password_reset_completed', get_client_ip(), request.headers.get('User-Agent'))
            
            return jsonify({'message': 'Password reset successfully'}), 200
            
    except Exception as e:
        print(f"Error resetting password: {e}")
        return jsonify({'error': 'Password reset failed'}), 500


@bp.route('/me', methods=['GET'])
@login_required
def get_current_user():
    """Get current logged-in user - Protected route"""
    user = User.get_by_id(request.user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({'user': user.to_dict()}), 200


@bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """Logout endpoint (client-side token removal)"""
    log_activity(request.user_id, 'logout', get_client_ip(), request.headers.get('User-Agent'))
    
    # JWT is stateless, so we just log the action
    # Client should remove the token
    return jsonify({'message': 'Logged out successfully'}), 200