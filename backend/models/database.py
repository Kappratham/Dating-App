"""
Database module with support for SQLite (dev) and PostgreSQL (production)
Includes all tables needed for production: users, profiles, matches, messages,
reports, blocks, password reset tokens, email verification
"""

import sqlite3
import os
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime
from typing import Optional

# Try to import psycopg2 for PostgreSQL support
try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False

# Determine database type from DATABASE_URL
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///data/database.db')
IS_POSTGRES = DATABASE_URL.startswith('postgresql://') or DATABASE_URL.startswith('postgres://')

if IS_POSTGRES:
    DATABASE_PATH = DATABASE_URL
else:
    # SQLite path
    DATABASE_PATH = Path(__file__).parent.parent.parent / 'data' / 'database.db'


@contextmanager
def get_db():
    """
    Get database connection with proper context management.
    Supports both SQLite (dev) and PostgreSQL (production)
    """
    if IS_POSTGRES:
        if not POSTGRES_AVAILABLE:
            raise Exception("PostgreSQL support requires psycopg2. Install: pip install psycopg2-binary")
        
        conn = psycopg2.connect(DATABASE_URL)
        conn.row_factory = RealDictCursor
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    else:
        # SQLite
        conn = sqlite3.connect(str(DATABASE_PATH))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()


def init_db():
    """
    Initialize database with all required tables.
    Handles both SQLite and PostgreSQL schemas.
    """
    
    # Ensure data directory exists (SQLite only)
    if not IS_POSTGRES:
        DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    print(f"Initializing database ({'PostgreSQL' if IS_POSTGRES else 'SQLite'})...")
    
    with get_db() as conn:
        # Use appropriate SQL for each database
        if IS_POSTGRES:
            conn.executescript = lambda sql: conn.cursor().execute(sql)
        
        # Main schema
        schema_sql = """
            -- Users table
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_verified BOOLEAN DEFAULT FALSE,
                is_active BOOLEAN DEFAULT TRUE,
                last_active TIMESTAMP,
                verification_token TEXT,
                verification_token_expires TIMESTAMP
            );
            
            -- Profiles table
            CREATE TABLE IF NOT EXISTS profiles (
                id SERIAL PRIMARY KEY,
                user_id INTEGER UNIQUE NOT NULL,
                
                -- Basic Info
                name VARCHAR(100) NOT NULL,
                age INTEGER NOT NULL CHECK (age >= 18 AND age <= 100),
                gender VARCHAR(20) NOT NULL,
                looking_for VARCHAR(20) NOT NULL,
                
                -- About
                bio TEXT,
                location VARCHAR(200),
                occupation VARCHAR(100),
                education VARCHAR(100),
                height INTEGER,
                
                -- Prompts (dating questions)
                prompt1_question TEXT,
                prompt1_answer TEXT,
                prompt2_question TEXT,
                prompt2_answer TEXT,
                prompt3_question TEXT,
                prompt3_answer TEXT,
                
                -- Preferences
                interests TEXT,
                dealbreakers TEXT,
                
                -- Photos (JSON array of file paths)
                photos TEXT,
                is_photo_verified BOOLEAN DEFAULT FALSE,
                
                -- Metadata
                profile_completed BOOLEAN DEFAULT FALSE,
                completion_percentage INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            
            -- Matches table
            CREATE TABLE IF NOT EXISTS matches (
                id SERIAL PRIMARY KEY,
                user1_id INTEGER NOT NULL,
                user2_id INTEGER NOT NULL,
                compatibility_score REAL,
                status VARCHAR(20) DEFAULT 'pending',
                user1_action VARCHAR(20) DEFAULT 'pending',
                user2_action VARCHAR(20) DEFAULT 'pending',
                matched_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                
                FOREIGN KEY (user1_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (user2_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE(user1_id, user2_id)
            );
            
            -- Messages table
            CREATE TABLE IF NOT EXISTS messages (
                id SERIAL PRIMARY KEY,
                match_id INTEGER NOT NULL,
                sender_id INTEGER NOT NULL,
                receiver_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                read_at TIMESTAMP,
                is_flagged BOOLEAN DEFAULT FALSE,
                
                FOREIGN KEY (match_id) REFERENCES matches(id) ON DELETE CASCADE,
                FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE
            );
            
            -- Prompt library (predefined questions)
            CREATE TABLE IF NOT EXISTS prompt_library (
                id SERIAL PRIMARY KEY,
                question TEXT NOT NULL UNIQUE,
                category VARCHAR(50),
                is_active BOOLEAN DEFAULT TRUE
            );
            
            -- User reports (for safety)
            CREATE TABLE IF NOT EXISTS user_reports (
                id SERIAL PRIMARY KEY,
                reporter_id INTEGER NOT NULL,
                reported_user_id INTEGER NOT NULL,
                reason VARCHAR(50) NOT NULL,
                description TEXT,
                status VARCHAR(20) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                resolved_at TIMESTAMP,
                resolved_by INTEGER,
                
                FOREIGN KEY (reporter_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (reported_user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            
            -- User blocks
            CREATE TABLE IF NOT EXISTS user_blocks (
                id SERIAL PRIMARY KEY,
                blocker_id INTEGER NOT NULL,
                blocked_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                
                FOREIGN KEY (blocker_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (blocked_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE(blocker_id, blocked_id)
            );
            
            -- Password reset tokens
            CREATE TABLE IF NOT EXISTS password_reset_tokens (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                token TEXT UNIQUE NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                used_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            
            -- Activity log (for monitoring)
            CREATE TABLE IF NOT EXISTS activity_log (
                id SERIAL PRIMARY KEY,
                user_id INTEGER,
                action VARCHAR(100) NOT NULL,
                ip_address VARCHAR(45),
                user_agent TEXT,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
        """
        
        # Replace SERIAL with AUTOINCREMENT for SQLite
        if not IS_POSTGRES:
            schema_sql = schema_sql.replace('SERIAL PRIMARY KEY', 'INTEGER PRIMARY KEY AUTOINCREMENT')
            schema_sql = schema_sql.replace('VARCHAR(255)', 'TEXT')
            schema_sql = schema_sql.replace('VARCHAR(200)', 'TEXT')
            schema_sql = schema_sql.replace('VARCHAR(100)', 'TEXT')
            schema_sql = schema_sql.replace('VARCHAR(50)', 'TEXT')
            schema_sql = schema_sql.replace('VARCHAR(20)', 'TEXT')
            schema_sql = schema_sql.replace('VARCHAR(45)', 'TEXT')
        
        # Execute schema
        if IS_POSTGRES:
            cursor = conn.cursor()
            cursor.execute(schema_sql)
        else:
            conn.executescript(schema_sql)
        
        # Create indexes for performance
        index_sql = """
            CREATE INDEX IF NOT EXISTS idx_profiles_user ON profiles(user_id);
            CREATE INDEX IF NOT EXISTS idx_profiles_location ON profiles(location);
            CREATE INDEX IF NOT EXISTS idx_profiles_gender ON profiles(gender);
            CREATE INDEX IF NOT EXISTS idx_profiles_age ON profiles(age);
            CREATE INDEX IF NOT EXISTS idx_matches_user1 ON matches(user1_id);
            CREATE INDEX IF NOT EXISTS idx_matches_user2 ON matches(user2_id);
            CREATE INDEX IF NOT EXISTS idx_matches_status ON matches(status);
            CREATE INDEX IF NOT EXISTS idx_messages_match ON messages(match_id);
            CREATE INDEX IF NOT EXISTS idx_messages_sender ON messages(sender_id);
            CREATE INDEX IF NOT EXISTS idx_messages_created ON messages(created_at);
            CREATE INDEX IF NOT EXISTS idx_reports_reported ON user_reports(reported_user_id);
            CREATE INDEX IF NOT EXISTS idx_reports_status ON user_reports(status);
            CREATE INDEX IF NOT EXISTS idx_blocks_blocker ON user_blocks(blocker_id);
            CREATE INDEX IF NOT EXISTS idx_blocks_blocked ON user_blocks(blocked_id);
            CREATE INDEX IF NOT EXISTS idx_activity_user ON activity_log(user_id);
            CREATE INDEX IF NOT EXISTS idx_activity_created ON activity_log(created_at);
        """
        
        if IS_POSTGRES:
            cursor.execute(index_sql)
        else:
            conn.executescript(index_sql)
        
        # Insert default prompts
        default_prompts = [
            ("A perfect Sunday for me is...", "lifestyle"),
            ("I'm looking for someone who...", "preferences"),
            ("My love language is...", "personality"),
            ("The way to win me over is...", "personality"),
            ("I'm weirdly attracted to...", "fun"),
            ("Best travel story I have...", "lifestyle"),
            ("Two truths and a lie...", "fun"),
            ("I won't shut up about...", "interests"),
            ("Dating me is like...", "personality"),
            ("My simple pleasures are...", "lifestyle"),
            ("I'm most competitive about...", "personality"),
            ("The key to my heart is...", "preferences"),
            ("I'm the type of texter who...", "personality"),
            ("My most controversial opinion is...", "fun"),
            ("I'm overly invested in...", "interests")
        ]
        
        cursor = conn.cursor()
        for question, category in default_prompts:
            try:
                cursor.execute("""
                    INSERT INTO prompt_library (question, category)
                    VALUES (?, ?)
                    ON CONFLICT (question) DO NOTHING
                """ if not IS_POSTGRES else """
                    INSERT INTO prompt_library (question, category)
                    VALUES (%s, %s)
                    ON CONFLICT (question) DO NOTHING
                """, (question, category))
            except:
                # Ignore duplicates
                pass
        
        conn.commit()
    
    print("✅ Database initialized successfully!")


def log_activity(user_id: Optional[int], action: str, ip_address: Optional[str] = None, 
                 user_agent: Optional[str] = None, metadata: Optional[str] = None):
    """Log user activity for monitoring and security"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO activity_log (user_id, action, ip_address, user_agent, metadata)
                VALUES (?, ?, ?, ?, ?)
            """ if not IS_POSTGRES else """
                INSERT INTO activity_log (user_id, action, ip_address, user_agent, metadata)
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, action, ip_address, user_agent, metadata))
            conn.commit()
    except Exception as e:
        print(f"Failed to log activity: {e}")


if __name__ == "__main__":
    init_db()