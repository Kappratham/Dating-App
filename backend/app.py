"""
MAIN APPLICATION  
Entry point for the DailyMatch backend server
"""

from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from pathlib import Path
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# -------------------------------------------------------------------
# PATH SETUP
# -------------------------------------------------------------------

backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# -------------------------------------------------------------------
# APP SETUP
# -------------------------------------------------------------------

# Define the frontend directory
frontend_dir = backend_dir.parent / "Forntend"

app = Flask(__name__, static_folder=str(frontend_dir), static_url_path='')

# Configuration from environment
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['FLASK_ENV'] = os.getenv('FLASK_ENV', 'development')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 5242880))  # 5MB default

# Session security
app.config['SESSION_COOKIE_SECURE'] = os.getenv('SESSION_COOKIE_SECURE', 'False') == 'True'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# Validate secret key
if not app.config['SECRET_KEY'] or app.config['SECRET_KEY'] == 'your-secret-key-change-in-production':
    raise ValueError("SECRET_KEY must be set in .env file! Generate one with: python -c 'import secrets; print(secrets.token_hex(32))'")

# Enable CORS with proper configuration
if app.config['FLASK_ENV'] == 'production':
    allowed_origins = os.getenv('FRONTEND_URL', 'http://localhost:5000').split(',')
    CORS(app, origins=allowed_origins, supports_credentials=True)
else:
    CORS(app, supports_credentials=True)  # Allow all in development

# Rate Limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri=os.getenv('RATELIMIT_STORAGE_URL', 'memory://')
)

# Upload root: data/uploads
UPLOAD_ROOT = backend_dir.parent / "data" / "uploads"
app.config["UPLOAD_FOLDER"] = str(UPLOAD_ROOT)

# Make sure upload directories exist
(UPLOAD_ROOT / "profiles").mkdir(parents=True, exist_ok=True)
(UPLOAD_ROOT / "verification").mkdir(parents=True, exist_ok=True)

# -------------------------------------------------------------------
# BLUEPRINT IMPORTS (NO CIRCULAR IMPORTS)
# -------------------------------------------------------------------

from routes.auth import bp as auth_bp
from routes.profile import bp as profile_bp
from routes.matches import bp as matches_bp
from routes.chat import bp as chat_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(profile_bp, url_prefix='/api/profile')
app.register_blueprint(matches_bp, url_prefix='/api/matches')
app.register_blueprint(chat_bp, url_prefix='/api/chat')

# -------------------------------------------------------------------
# HEALTH CHECK & FILE SERVING
# -------------------------------------------------------------------

@app.route("/api/health")
def health_check():
    """
    Returns 200 if server and database are OK.
    """
    try:
        from models.database import get_db

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
        db_status = "ok"
    except Exception as e:
        db_status = f"error: {e}"

    return jsonify({
        "status": "healthy",
        "database": db_status,
        "app": "DailyMatch",
        "version": "2.0.0",
        "environment": app.config['FLASK_ENV']
    }), 200


@app.route("/api/uploads/<path:filename>")
def serve_uploads(filename: str):
    """
    Serve uploaded files from data/uploads.

    Example:
        /api/uploads/profiles/user_1_1700000000_photo.jpg
    """
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

# -------------------------------------------------------------------
# ERROR HANDLERS
# -------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(413)
def file_too_large(e):
    return jsonify({"error": "File too large. Maximum size is 5MB"}), 413


@app.errorhandler(429)
def ratelimit_handler(e):
    return jsonify({"error": "Rate limit exceeded. Please try again later."}), 429


@app.errorhandler(500)
def internal_error(e):
    # Log the error in production
    if app.config['FLASK_ENV'] == 'production':
        import traceback
        print(f"Internal error: {traceback.format_exc()}")
    return jsonify({"error": "Internal server error"}), 500

# -------------------------------------------------------------------
# SECURITY HEADERS
# -------------------------------------------------------------------

@app.after_request
def add_security_headers(response):
    """Add security headers to all responses"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    
    if app.config['FLASK_ENV'] == 'production':
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    
    return response

# -------------------------------------------------------------------
# MAIN ENTRY POINT
# -------------------------------------------------------------------

if __name__ == "__main__":
    # Initialize database schema
    from models.database import init_db

    print("Initializing database...")
    init_db()

    print("\n" + "=" * 60)
    print("💘 DailyMatch Backend Server")
    print("=" * 60)
    print(f"🌐 Server:  http://localhost:5000")
    print(f"📊 Environment: {app.config['FLASK_ENV']}")
    print(f"🔒 Rate Limiting: Enabled")
    print("\n📍 API Endpoints:")
    print("")
    print("   Auth:")
    print("     POST /api/auth/signup")
    print("     POST /api/auth/login")
    print("     GET  /api/auth/me")
    print("")
    print("   Profile:")
    print("     GET  /api/profile/prompts")
    print("     POST /api/profile/create")
    print("     GET  /api/profile/me")
    print("     PUT  /api/profile/update")
    print("     POST /api/profile/photos/upload")
    print("")
    print("   Matches:")
    print("     GET  /api/matches/daily")
    print("     POST /api/matches/action")
    print("")
    print("   Chat:")
    print("     GET  /api/chat/conversations")
    print("     GET  /api/chat/thread/<match_id>")
    print("     POST /api/chat/send")
    print("")
    print("   Health:")
    print("     GET  /api/health")
    print("=" * 60 + "\n")

    # Run with appropriate settings
    debug_mode = app.config['FLASK_ENV'] != 'production'
    app.run(debug=debug_mode, host="0.0.0.0", port=5000)