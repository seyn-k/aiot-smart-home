"""
Firebase Admin SDK integration (OPTIONAL).
This module is only needed if you want to support Firebase Authentication tokens.
The backend works fine with its native JWT authentication without Firebase.
"""

import os

# Firebase is optional - only initialize if explicitly configured
FIREBASE_ENABLED = False
_firebase_app = None

def _init_firebase():
    """Initialize Firebase Admin SDK if configured."""
    global FIREBASE_ENABLED, _firebase_app
    
    if _firebase_app is not None:
        return FIREBASE_ENABLED
    
    try:
        import firebase_admin
        from firebase_admin import credentials
        
        # Try to get settings from config
        try:
            from app.config import settings
            project_id = settings.firebase_project_id
        except:
            project_id = os.environ.get('FIREBASE_PROJECT_ID', '')
        
        # Check for service account file (most secure)
        # 1. First check GOOGLE_APPLICATION_CREDENTIALS env var
        # 2. Then check common file locations
        service_account_path = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
        
        # Fallback paths to check if env var not set
        if not service_account_path:
            possible_paths = [
                './firebase-service-account.json',
                'firebase-service-account.json',
                '../firebase-service-account.json',
            ]
            for path in possible_paths:
                if os.path.exists(path):
                    service_account_path = path
                    break
        
        if service_account_path and os.path.exists(service_account_path):
            if not firebase_admin._apps:
                cred = credentials.Certificate(service_account_path)
                _firebase_app = firebase_admin.initialize_app(cred)
                FIREBASE_ENABLED = True
                print(f"✓ Firebase Admin SDK initialized with service account: {service_account_path}")
        elif project_id:
            # Initialize with just project ID (can verify tokens but limited functionality)
            if not firebase_admin._apps:
                _firebase_app = firebase_admin.initialize_app(options={'projectId': project_id})
                FIREBASE_ENABLED = True
                print(f"✓ Firebase Admin SDK initialized for project: {project_id}")
        else:
            print("ℹ Firebase not configured - using native JWT auth only")
            
    except ImportError:
        print("ℹ firebase-admin not installed - using native JWT auth only")
    except Exception as e:
        print(f"⚠ Firebase initialization skipped: {e}")
    
    return FIREBASE_ENABLED

# Initialize on module load
_init_firebase()


def verify_firebase_token(token: str):
    """
    Verify a Firebase ID token.
    Returns the decoded token payload if valid, None otherwise.
    """
    if not FIREBASE_ENABLED:
        return None
    
    try:
        from firebase_admin import auth
        decoded_token = auth.verify_id_token(token)
        return decoded_token
    except Exception as e:
        print(f"Firebase token verification failed: {e}")
        
        # FALLBACK FOR DEV: Try to decode without signature verification
        # WARNING: This is insecure and should only be used in development
        try:
            from app.config import settings
            is_debug = settings.debug
        except:
            is_debug = os.environ.get('DEBUG', 'false').lower() == 'true'
            
        if is_debug:
            try:
                from jose import jwt
                decoded_token = jwt.get_unverified_claims(token)
                print("⚠ WARNING: Using unverified Firebase token (Dev Mode Only)")
                return decoded_token
            except Exception as e2:
                print(f"Fallback verification also failed: {e2}")
        
        return None


def get_firebase_config():
    """
    Get Firebase configuration for client-side use.
    Returns a dictionary with Firebase config or None if not configured.
    """
    try:
        from app.config import settings
        
        if not settings.firebase_project_id:
            return None
            
        return {
            "apiKey": settings.firebase_api_key,
            "authDomain": settings.firebase_auth_domain,
            "projectId": settings.firebase_project_id,
            "storageBucket": settings.firebase_storage_bucket,
            "messagingSenderId": settings.firebase_messaging_sender_id,
            "appId": settings.firebase_app_id,
            "measurementId": settings.firebase_measurement_id,
        }
    except:
        return None

