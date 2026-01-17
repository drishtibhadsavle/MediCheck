"""
Firebase Configuration Module
Handles Firebase initialization and configuration
"""

import os
from firebase_admin import credentials, initialize_app, auth, messaging
import json

# Firebase configuration
FIREBASE_CONFIG = {
    'apiKey': os.getenv('FIREBASE_API_KEY', 'YOUR_API_KEY'),
    'authDomain': os.getenv('FIREBASE_AUTH_DOMAIN', 'your-project.firebaseapp.com'),
    'projectId': os.getenv('FIREBASE_PROJECT_ID', 'your-project-id'),
    'storageBucket': os.getenv('FIREBASE_STORAGE_BUCKET', 'your-project.appspot.com'),
    'messagingSenderId': os.getenv('FIREBASE_MESSAGING_SENDER_ID', 'YOUR_SENDER_ID'),
    'appId': os.getenv('FIREBASE_APP_ID', 'YOUR_APP_ID'),
    'measurementId': os.getenv('FIREBASE_MEASUREMENT_ID', 'YOUR_MEASUREMENT_ID'),
    'vapidKey': os.getenv('FIREBASE_VAPID_KEY', 'YOUR_VAPID_KEY')
}

# Firebase Admin SDK initialization
_firebase_app = None

def initialize_firebase():
    """
    Initialize Firebase Admin SDK with service account credentials
    Call this once at application startup
    """
    global _firebase_app
    
    if _firebase_app is not None:
        return _firebase_app
    
    try:
        # Check if service account file exists
        service_account_path = 'firebase-service-account.json'
        
        if os.path.exists(service_account_path):
            # Load from file
            cred = credentials.Certificate(service_account_path)
        else:
            # Try to load from environment variable (JSON string)
            service_account_json = os.getenv('FIREBASE_SERVICE_ACCOUNT')
            if service_account_json:
                cred_dict = json.loads(service_account_json)
                cred = credentials.Certificate(cred_dict)
            else:
                # For development - create a mock credential
                # In production, you MUST provide a real service account
                print("WARNING: No Firebase service account found. Firebase features will not work.")
                print("Please provide firebase-service-account.json or FIREBASE_SERVICE_ACCOUNT environment variable.")
                return None
        
        # Initialize Firebase
        _firebase_app = initialize_app(cred)
        print("Firebase initialized successfully")
        return _firebase_app
        
    except Exception as e:
        print(f"Error initializing Firebase: {e}")
        return None

def get_firebase_app():
    """Get the initialized Firebase app instance"""
    return _firebase_app

def get_firebase_config():
    """
    Get Firebase configuration for frontend
    Returns a dictionary with Firebase config for the web SDK
    """
    return {
        'apiKey': FIREBASE_CONFIG['apiKey'],
        'authDomain': FIREBASE_CONFIG['authDomain'],
        'projectId': FIREBASE_CONFIG['projectId'],
        'storageBucket': FIREBASE_CONFIG['storageBucket'],
        'messagingSenderId': FIREBASE_CONFIG['messagingSenderId'],
        'appId': FIREBASE_CONFIG['appId'],
        'measurementId': FIREBASE_CONFIG['measurementId']
    }

def get_vapid_key():
    """Get VAPID key for web push notifications"""
    return FIREBASE_CONFIG['vapidKey']

def is_firebase_enabled():
    """Check if Firebase is properly configured and enabled"""
    return _firebase_app is not None and FIREBASE_CONFIG['apiKey'] != 'YOUR_API_KEY'
