# 💝 DailyMatch - AI-Powered Dating App

A modern dating application that focuses on quality over quantity, providing users with 5 curated matches daily based on deep compatibility analysis. Features AI-powered conversation assistance and profile optimization.

![Status](https://img.shields.io/badge/status-beta-yellow)
![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/flask-3.0.0-green)

---

## 🌟 Features

### Core Functionality
- ✅ **User Authentication**: Secure signup/login with JWT tokens
- ✅ **Profile Management**: Create detailed profiles with photos and personality prompts
- ✅ **Smart Matching**: AI-powered compatibility scoring (5 matches per day)
- ✅ **Real-time Chat**: Message your matches
- ✅ **AI Conversation Assistant**: Get icebreaker suggestions and profile improvements
- ✅ **Photo Uploads**: Multiple profile photos with secure storage

### AI Integration (Powered by Ollama)
- 🤖 **Profile Answer Improvement**: AI enhances your dating profile responses
- 💬 **Icebreaker Generation**: Personalized conversation starters based on profiles
- 🎯 **Compatibility Analysis**: Match scoring based on interests, values, and preferences

---

## 🏗️ Tech Stack

### Backend
- **Framework**: Flask 3.0
- **Database**: SQLite (PostgreSQL recommended for production)
- **Authentication**: JWT (PyJWT)
- **Password Hashing**: bcrypt
- **AI**: Ollama (Llama 2)

### Frontend
- **HTML5 + CSS3 + Vanilla JavaScript**
- **Responsive Design**: Mobile-first approach
- **Modern UI**: Glassmorphism, animations, micro-interactions

---

## 📋 Prerequisites

- **Python 3.8+**
- **Node.js** (optional, for frontend tooling)
- **Ollama** (for AI features) - [Download here](https://ollama.ai)

---

## 🚀 Installation

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd "dating app"
```

### 2. Set Up Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory:

```env
# Generate secret key with: python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=your-super-secret-key-here-change-this
FLASK_ENV=development
DATABASE_URL=sqlite:///data/database.db

# Ollama AI Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2:7b-chat-q4_0
```

### 5. Set Up Ollama (AI Features)
```bash
# Install Ollama from https://ollama.ai

# Pull the AI model
ollama pull llama2:7b-chat-q4_0

# Start Ollama server (should run on port 11434)
ollama serve
```

### 6. Initialize Database
```bash
python backend/app.py
# This will create the database and tables automatically
```

### 7. (Optional) Populate Test Data
```bash
# Create sample users and profiles for testing
python populate_test_data.py
```

---

## 🎮 Running the Application

### Start the Backend Server
```bash
python backend/app.py
```

The server will start at: **http://localhost:5000**

### Access the Application
Open your browser and navigate to:
- **Landing Page**: http://localhost:5000
- **Login**: http://localhost:5000/login.html
- **Signup**: http://localhost:5000/signup.html
- **App**: http://localhost:5000/app.html (after login)

### API Health Check
```bash
curl http://localhost:5000/api/health
```

---

## 📁 Project Structure

```
dating app/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── models/
│   │   ├── database.py        # Database schema & initialization
│   │   ├── user.py            # User model
│   │   ├── profile.py         # Profile model
│   │   ├── match.py           # Match model
│   │   └── message.py         # Message model
│   ├── routes/
│   │   ├── auth.py            # Authentication endpoints
│   │   ├── profile.py         # Profile endpoints
│   │   ├── matches.py         # Matching endpoints
│   │   └── chat.py            # Chat endpoints
│   ├── services/
│   │   ├── ai_service.py      # Ollama AI integration
│   │   └── matching_service.py# Matching algorithm
│   └── utils/                 # Helper functions
├── Forntend/
│   ├── index.html             # Landing page
│   ├── login.html             # Login page
│   ├── signup.html            # Signup page
│   ├── app.html               # Main app interface
│   ├── css/                   # Stylesheets
│   │   ├── styles.css
│   │   ├── animations.css
│   │   ├── interactive.css
│   │   └── responsive.css
│   ├── js/                    # JavaScript
│   │   ├── api.js             # API service layer
│   │   ├── app.js             # App logic
│   │   ├── auth.js            # Auth handling
│   │   ├── main.js            # Main scripts
│   │   └── interactive.js     # UI interactions
│   └── assets/                # Images, icons, etc.
├── data/
│   ├── database.db            # SQLite database (auto-created)
│   └── uploads/               # User-uploaded files
│       ├── profiles/
│       └── verification/
├── tests/                     # Test scripts
├── .env                       # Environment variables (create this)
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

---

## 🔑 API Endpoints

### Authentication
- `POST /api/auth/signup` - Create new account
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user

### Profile
- `GET /api/profile/prompts` - Get dating prompt questions
- `POST /api/profile/create` - Create profile
- `GET /api/profile/me` - Get my profile
- `PUT /api/profile/update` - Update profile
- `POST /api/profile/photos/upload` - Upload photo

### Matches
- `GET /api/matches/daily` - Get daily matches
- `POST /api/matches/action` - Like/pass on a match

### Chat
- `GET /api/chat/conversations` - Get all conversations
- `GET /api/chat/thread/<match_id>` - Get chat thread
- `POST /api/chat/send` - Send message

### Health
- `GET /api/health` - Server health check

---

## 🧪 Testing

### Run Test Suite
```bash
# Quick AI service test
python test_ai_quick.py

# Comprehensive tests
python run_tests.py

# Verify matching algorithm
python verify_matching.py
```

### Manual Testing
Use the test user credentials created by `populate_test_data.py`:
- **Email**: `test1@example.com` to `test50@example.com`
- **Password**: `password123`

---

## 🔒 Security Notes

⚠️ **IMPORTANT**: This is a development/beta version. Before deploying to production:

1. **Change the SECRET_KEY** in `.env` to a strong random value
2. **Use PostgreSQL** instead of SQLite
3. **Enable HTTPS/SSL**
4. **Add rate limiting** (see CRITICAL_FIXES.md)
5. **Implement input validation** (see CRITICAL_FIXES.md)
6. **Use cloud storage** for files (AWS S3, Cloudinary)
7. **Add monitoring** (Sentry, New Relic)

See `CRITICAL_FIXES.md` for detailed security improvements.

---

## 📊 Database Schema

### Users Table
- `id`, `email`, `password_hash`, `created_at`, `is_verified`, `last_active`

### Profiles Table
- User info: `name`, `age`, `gender`, `looking_for`
- Details: `bio`, `location`, `occupation`, `education`, `height`
- Prompts: 3 question-answer pairs
- Media: `photos` (JSON array)

### Matches Table
- `user1_id`, `user2_id`, `compatibility_score`, `status`, `matched_at`

### Messages Table
- `match_id`, `sender_id`, `receiver_id`, `message`, `created_at`, `read_at`

---

## 🌐 Deployment

### Quick Deploy Options

#### Option 1: Heroku
```bash
# Install Heroku CLI, then:
heroku create your-app-name
heroku addons:create heroku-postgresql
git push heroku main
```

#### Option 2: Railway
1. Connect your GitHub repo
2. Add PostgreSQL database
3. Set environment variables
4. Deploy!

#### Option 3: DigitalOcean App Platform
1. Upload code to GitHub
2. Create new app
3. Configure build & environment
4. Deploy

**Note**: Ollama AI features require a server with sufficient resources. Consider using a cloud VM or serverless AI API alternatives (OpenAI, Anthropic) for production.

---

## 🐛 Known Issues

1. **Database Schema Duplication**: `database.py` has duplicate CREATE TABLE (see CRITICAL_FIXES.md)
2. **No Email Verification**: `is_verified` field exists but flow not implemented
3. **SQLite Limitations**: Not suitable for high traffic (switch to PostgreSQL)
4. **No Real-time Chat**: Currently uses polling (implement WebSockets)
5. **Geolocation**: Frontend shows distance but backend doesn't calculate it

See `COMPLETENESS_ASSESSMENT.md` for full list.

---

## 🗺️ Roadmap

### Version 1.0 (Current - Beta)
- [x] User authentication
- [x] Profile creation
- [x] Matching algorithm
- [x] Basic chat
- [x] AI integration

### Version 1.1 (Planned)
- [ ] Email verification
- [ ] Password reset
- [ ] Photo verification
- [ ] User reporting/blocking
- [ ] Real-time chat (WebSockets)

### Version 2.0 (Future)
- [ ] Mobile app (React Native)
- [ ] Video chat
- [ ] Advanced filters
- [ ] Premium subscriptions
- [ ] Push notifications

---

## 🤝 Contributing

This is a personal project, but suggestions and feedback are welcome!

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

## 📄 License

This project is for educational/portfolio purposes.

---

## 📧 Contact

**Developer**: [Your Name]
**Email**: [Your Email]
**GitHub**: [Your GitHub]

---

## 🙏 Acknowledgments

- **Ollama** for local AI inference
- **Flask** framework and community
- Inspired by modern dating apps (Hinge, Bumble, Coffee Meets Bagel)

---

## 📚 Additional Documentation

- **Complete Assessment**: See `COMPLETENESS_ASSESSMENT.md`
- **Critical Fixes**: See `CRITICAL_FIXES.md`
- **AI Service Guide**: See `AI_SERVICE_TEST_GUIDE.md`

---

**Built with ❤️ for meaningful connections**
