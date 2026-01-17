"""
Firebase Authentication Helper Module
Handles Firebase user authentication, role management, and token verification
"""

from firebase_admin import auth
from firebase_config import initialize_firebase, is_firebase_enabled
import sqlite3
import os

# Initialize Firebase
initialize_firebase()

def verify_id_token(id_token):
    """
    Verify Firebase ID token and return user info
    
    Args:
        id_token: Firebase ID token from client
        
    Returns:
        tuple: (uid, role, email) or (None, None, None) if invalid
    """
    if not is_firebase_enabled():
        return None, None, None
    
    try:
        decoded_token = auth.verify_id_token(id_token)
        uid = decoded_token['uid']
        email = decoded_token.get('email', '')
        
        # Get custom claims for role
        role = decoded_token.get('role', 'patient')
        
        return uid, role, email
    except Exception as e:
        print(f"Error verifying Firebase token: {e}")
        return None, None, None

def create_firebase_user(email, password, display_name=None):
    """
    Create a new Firebase user
    
    Args:
        email: User email
        password: User password
        display_name: Optional display name
        
    Returns:
        UserRecord or None if failed
    """
    if not is_firebase_enabled():
        return None
    
    try:
        user = auth.create_user(
            email=email,
            password=password,
            display_name=display_name
        )
        return user
    except Exception as e:
        print(f"Error creating Firebase user: {e}")
        return None

def set_user_role(uid, role):
    """
    Set custom claims for user role
    
    Args:
        uid: Firebase user UID
        role: Role ('patient', 'doctor', 'admin')
        
    Returns:
        bool: Success status
    """
    if not is_firebase_enabled():
        return False
    
    try:
        auth.set_custom_user_claims(uid, {'role': role})
        return True
    except Exception as e:
        print(f"Error setting user role: {e}")
        return False

def get_user_by_email(email):
    """
    Get Firebase user by email
    
    Args:
        email: User email
        
    Returns:
        UserRecord or None if not found
    """
    if not is_firebase_enabled():
        return None
    
    try:
        user = auth.get_user_by_email(email)
        return user
    except auth.UserNotFoundError:
        return None
    except Exception as e:
        print(f"Error getting user by email: {e}")
        return None

def get_user(uid):
    """
    Get Firebase user by UID
    
    Args:
        uid: Firebase user UID
        
    Returns:
        UserRecord or None if not found
    """
    if not is_firebase_enabled():
        return None
    
    try:
        user = auth.get_user(uid)
        return user
    except auth.UserNotFoundError:
        return None
    except Exception as e:
        print(f"Error getting user: {e}")
        return None

def delete_user(uid):
    """
    Delete Firebase user
    
    Args:
        uid: Firebase user UID
        
    Returns:
        bool: Success status
    """
    if not is_firebase_enabled():
        return False
    
    try:
        auth.delete_user(uid)
        return True
    except Exception as e:
        print(f"Error deleting user: {e}")
        return False

def update_user_password(uid, new_password):
    """
    Update user password
    
    Args:
        uid: Firebase user UID
        new_password: New password
        
    Returns:
        bool: Success status
    """
    if not is_firebase_enabled():
        return False
    
    try:
        auth.update_user(uid, password=new_password)
        return True
    except Exception as e:
        print(f"Error updating password: {e}")
        return False

def sync_firebase_user_with_db(uid, email, display_name=None):
    """
    Sync Firebase user with local database
    
    Args:
        uid: Firebase user UID
        email: User email
        display_name: Optional display name
        
    Returns:
        int: Local user ID or None if failed
    """
    try:
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        
        # Check if user already exists
        cursor.execute('SELECT id FROM users WHERE firebase_uid = ?', (uid,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            # User exists, return ID
            conn.close()
            return existing_user[0]
        
        # Create new user in local DB
        username = email.split('@')[0]
        cursor.execute('''
            INSERT INTO users (username, email, firebase_uid, user_type)
            VALUES (?, ?, ?, ?)
        ''', (username, email, uid, 'patient'))
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return user_id
    except Exception as e:
        print(f"Error syncing user with DB: {e}")
        return None

def get_local_user_id_from_firebase(uid):
    """
    Get local user ID from Firebase UID
    
    Args:
        uid: Firebase user UID
        
    Returns:
        int: Local user ID or None if not found
    """
    try:
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, user_type FROM users WHERE firebase_uid = ?', (uid,))
        user = cursor.fetchone()
        
        conn.close()
        
        if user:
            return user[0], user[1]
        return None, None
    except Exception as e:
        print(f"Error getting local user ID: {e}")
        return None, None

def register_doctor_firebase(email, password, display_name, specialization):
    """
    Register a new doctor with Firebase and local database
    
    Args:
        email: Doctor email
        password: Doctor password
        display_name: Doctor name
        specialization: Doctor specialization
        
    Returns:
        dict: {'success': bool, 'user_id': int, 'firebase_uid': str, 'message': str}
    """
    if not is_firebase_enabled():
        return {
            'success': False,
            'message': 'Firebase is not enabled'
        }
    
    try:
        # Create Firebase user
        firebase_user = create_firebase_user(email, password, display_name)
        if not firebase_user:
            return {
                'success': False,
                'message': 'Failed to create Firebase user'
            }
        
        # Set doctor role
        set_user_role(firebase_user.uid, 'doctor')
        
        # Create local user
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        
        username = email.split('@')[0]
        cursor.execute('''
            INSERT INTO users (username, email, firebase_uid, user_type)
            VALUES (?, ?, ?, ?)
        ''', (username, email, firebase_user.uid, 'doctor'))
        
        user_id = cursor.lastrowid
        
        # Create doctor profile
        cursor.execute('''
            INSERT INTO doctors (user_id, name, specialization)
            VALUES (?, ?, ?)
        ''', (user_id, display_name, specialization))
        
        conn.commit()
        conn.close()
        
        return {
            'success': True,
            'user_id': user_id,
            'firebase_uid': firebase_user.uid,
            'message': 'Doctor registered successfully'
        }
    except Exception as e:
        print(f"Error registering doctor: {e}")
        return {
            'success': False,
            'message': str(e)
        }
