# 🔥 Critical Fixes Needed BEFORE Launch

These are **MUST-FIX** issues that pose security risks or break core functionality.

---

## 1. Fix Secret Key (5 minutes) 🔴

**Current Issue**: Using hardcoded insecure secret key
**Risk Level**: CRITICAL - Anyone can forge authentication tokens

**Fix**:
```bash
# In your terminal (PowerShell on Windows)
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output and add to `.env`:
```env
SECRET_KEY=<paste-the-generated-key-here>
FLASK_ENV=development
DATABASE_URL=sqlite:///data/database.db
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2:7b-chat-q4_0
```

Then update `backend/app.py`:
```python
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder=str(frontend_dir), static_url_path='')
app.secret_key = os.getenv('SECRET_KEY')  # Instead of hardcoded value
```

---

## 2. Fix Duplicate Database Schema (2 minutes) 🔴

**Current Issue**: `database.py` has duplicate `CREATE TABLE profiles` (will cause errors)
**Risk Level**: HIGH - Database initialization will fail

**Fix**: Remove the duplicate CREATE TABLE statement at lines 123-149 in `backend/models/database.py`

---

## 3. Add Input Validation (30 minutes) 🔴

**Current Issue**: No validation on user inputs
**Risk Level**: HIGH - SQL injection, XSS, data corruption

**Fix Examples**:

In `backend/routes/auth.py`:
```python
def validate_email(email):
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    # At least 8 chars, one uppercase, one lowercase, one number
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if not any(c.isupper() for c in password):
        return False, "Password must contain uppercase letter"
    if not any(c.islower() for c in password):
        return False, "Password must contain lowercase letter"
    if not any(c.isdigit() for c in password):
        return False, "Password must contain a number"
    return True, "Valid"

# Use in signup route
@bp.route("/signup", methods=["POST"])
def signup():
    data = request.json
    email = data.get("email", "").strip()
    password = data.get("password", "")
    
    if not validate_email(email):
        return jsonify({"error": "Invalid email format"}), 400
    
    valid, msg = validate_password(password)
    if not valid:
        return jsonify({"error": msg}), 400
    
    # ... rest of signup logic
```

---

## 4. Add File Upload Validation (15 minutes) 🟡

**Current Issue**: Can upload any file type, any size
**Risk Level**: MEDIUM - Storage abuse, malware uploads

**Fix** in `backend/routes/profile.py`:
```python
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def validate_file_size(file):
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    return size <= MAX_FILE_SIZE

@bp.route("/photos/upload", methods=["POST"])
def upload_photo():
    if 'photo' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['photo']
    
    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Allowed: JPG, PNG, WebP"}), 400
    
    if not validate_file_size(file):
        return jsonify({"error": "File too large. Max 5MB"}), 400
    
    # ... rest of upload logic
```

---

## 5. Add Rate Limiting (10 minutes) 🟡

**Current Issue**: No protection against brute force or spam
**Risk Level**: MEDIUM - DoS attacks, account takeover attempts

**Install**:
```bash
pip install Flask-Limiter
```

**Fix** in `backend/app.py`:
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# In auth routes, add decorators:
@bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")  # Only 5 login attempts per minute
def login():
    # ... login logic
```

---

## 6. Add Basic Error Handling (Frontend) (20 minutes) 🟢

**Current Issue**: No user feedback when APIs fail
**Risk Level**: LOW - Poor UX, confused users

**Fix** in `Forntend/js/api.js`:
```javascript
async request(endpoint, options = {}) {
    try {
        // ... existing code ...
    } catch (error) {
        console.error('API Error:', error);
        
        // Show user-friendly error
        this.showError(error.message || 'Something went wrong. Please try again.');
        
        throw error;
    }
},

showError(message) {
    // Create toast notification
    const toast = document.createElement('div');
    toast.className = 'error-toast';
    toast.textContent = message;
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #ff4444;
        color: white;
        padding: 15px 20px;
        border-radius: 8px;
        z-index: 10000;
        animation: slideIn 0.3s ease;
    `;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}
```

Add CSS animation in `Forntend/css/styles.css`:
```css
@keyframes slideIn {
    from {
        transform: translateX(100%);
        opacity: 0;
    }
    to {
        transform: translateX(0);
        opacity: 1;
    }
}
```

---

## 7. Fix CORS for Production (5 minutes) 🟢

**Current Issue**: CORS set to allow all origins
**Risk Level**: LOW - Potential security issue in production

**Fix** in `backend/app.py`:
```python
# Replace
CORS(app)

# With
from flask_cors import CORS

if os.getenv('FLASK_ENV') == 'production':
    CORS(app, origins=[
        "https://yourdomain.com",
        "https://www.yourdomain.com"
    ])
else:
    CORS(app)  # Allow all in development
```

---

## ✅ Quick Checklist

Copy this checklist and check off as you complete each fix:

```
[ ] 1. Generate and set SECRET_KEY in .env
[ ] 2. Remove duplicate database schema
[ ] 3. Add email/password validation
[ ] 4. Add file upload validation
[ ] 5. Install and configure rate limiting
[ ] 6. Add frontend error handling
[ ] 7. Configure CORS properly
[ ] 8. Update requirements.txt with new packages
[ ] 9. Test all critical flows (signup, login, match, chat)
[ ] 10. Create a backup of your database
```

---

## 🧪 Testing After Fixes

After implementing these fixes, test:

1. **Auth Flow**:
   - Try signup with invalid email → Should show error
   - Try weak password → Should show error
   - Try valid signup → Should work
   - Try login with wrong password 6 times → Should be rate limited

2. **File Upload**:
   - Try uploading a .exe file → Should be rejected
   - Try uploading a 10MB image → Should be rejected
   - Try uploading a valid 2MB JPG → Should work

3. **API Errors**:
   - Disconnect backend and try to fetch matches → Should show error toast
   - Try invalid API call → Should handle gracefully

---

## 📦 Updated requirements.txt

After adding new packages, update:

```txt
Flask==3.0.0
Flask-CORS==4.0.0
Flask-Limiter==3.5.0
python-dotenv==1.0.0
bcrypt==4.1.1
PyJWT==2.8.0
pytest
black
requests
```

Run:
```bash
pip install -r requirements.txt
```

---

## 🚀 After These Fixes

Once you complete these 7 fixes, your app will be:
- ✅ **Secure enough** for beta testing
- ✅ **Resistant** to common attacks
- ✅ **User-friendly** with proper error messages
- ✅ **Protected** against abuse (rate limiting)

**Time Estimate**: 1.5 - 2 hours total

This gets you from 58% complete to **~75% complete** - ready for careful beta testing with friends!
