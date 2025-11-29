#!/usr/bin/env python3
"""
Start DailyMatch backend server
Run this from project root: python start_server.py
"""

import sys
from pathlib import Path

# Add backend to path
project_root = Path(__file__).parent
backend_dir = project_root / 'backend'
sys.path.insert(0, str(backend_dir))

if __name__ == '__main__':
    # Initialize database first
    from models.database import init_db
    print("Initializing database...")
    init_db()
    
    # Import and run app
    from app import app
    
    print("\n" + "="*60)
    print("💘 DailyMatch Backend Server")
    print("="*60)
    print("\n🌐 Server: http://localhost:5000")
    print("\n📍 API Endpoints:")
    print("   POST   /api/auth/signup")
    print("   POST   /api/auth/login")
    print("   GET    /api/auth/me (protected)")
    print("\n💡 Test with PowerShell:")
    print('   Invoke-WebRequest -Uri "http://localhost:5000/api/health"')
    print("\n" + "="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)