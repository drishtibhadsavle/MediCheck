"""
Add device_tokens table to database for Firebase Cloud Messaging
"""

import sqlite3
import os

def add_device_tokens_table():
    """Add device_tokens table to the database"""
    
    db_path = 'medical_app.db'
    
    if not os.path.exists(db_path):
        print(f"Database {db_path} not found!")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if table already exists
        cursor.execute('''
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='device_tokens'
        ''')
        
        if cursor.fetchone():
            print("device_tokens table already exists!")
            conn.close()
            return True
        
        # Create device_tokens table
        cursor.execute('''
            CREATE TABLE device_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Create index for faster lookups
        cursor.execute('''
            CREATE INDEX idx_device_tokens_user_id 
            ON device_tokens(user_id)
        ''')
        
        # Create index for token lookups
        cursor.execute('''
            CREATE INDEX idx_device_tokens_token 
            ON device_tokens(token)
        ''')
        
        conn.commit()
        conn.close()
        
        print("device_tokens table created successfully!")
        return True
        
    except Exception as e:
        print(f"Error creating device_tokens table: {e}")
        return False

def add_firebase_uid_to_users():
    """Add firebase_uid column to users table if it doesn't exist"""
    
    db_path = 'medical_app.db'
    
    if not os.path.exists(db_path):
        print(f"Database {db_path} not found!")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if column already exists
        cursor.execute('PRAGMA table_info(users)')
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'firebase_uid' in columns:
            print("firebase_uid column already exists in users table!")
            conn.close()
            return True
        
        # Add firebase_uid column
        cursor.execute('''
            ALTER TABLE users 
            ADD COLUMN firebase_uid TEXT UNIQUE
        ''')
        
        # Create index for faster lookups
        cursor.execute('''
            CREATE INDEX idx_users_firebase_uid 
            ON users(firebase_uid)
        ''')
        
        conn.commit()
        conn.close()
        
        print("firebase_uid column added to users table successfully!")
        return True
        
    except Exception as e:
        print(f"Error adding firebase_uid column: {e}")
        return False

if __name__ == '__main__':
    print("Adding Firebase support to database...")
    print("-" * 50)
    
    # Add firebase_uid column to users table
    print("\n1. Adding firebase_uid column to users table...")
    add_firebase_uid_to_users()
    
    # Add device_tokens table
    print("\n2. Adding device_tokens table...")
    add_device_tokens_table()
    
    print("\n" + "-" * 50)
    print("Database update complete!")
    print("\nYou can now use Firebase Authentication and Cloud Messaging.")
