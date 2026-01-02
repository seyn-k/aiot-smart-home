"""
Authentication endpoints.
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    verify_password, create_access_token, create_refresh_token,
    decode_token, TokenType
)
from app.core.dependencies import get_current_user
from app.repositories.user_repository import UserRepository
from app.schemas.user import (
    UserCreate, UserResponse, LoginRequest, TokenResponse,
    RefreshTokenRequest, PasswordChange
)
from app.schemas.common import APIResponse
from app.models.user import User

router = APIRouter()


@router.post("/register", response_model=APIResponse[UserResponse], status_code=201)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user account.
    
    - Validates email uniqueness
    - Hashes password securely
    - Creates user record
    """
    user_repo = UserRepository(db)
    
    # Check if email already exists
    existing = await user_repo.get_by_email(user_data.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    user = await user_repo.create(
        email=user_data.email,
        password=user_data.password,
        full_name=user_data.full_name,
        phone=user_data.phone,
        timezone=user_data.timezone
    )
    
    return APIResponse(
        data=UserResponse.model_validate(user),
        message="User registered successfully. Please verify your email."
    )


@router.post("/login", response_model=APIResponse[TokenResponse])
async def login(
    credentials: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate user and return JWT tokens.
    
    - First tries local database authentication
    - Falls back to Firebase Authentication if enabled
    - Auto-creates local user from Firebase if needed
    """
    user_repo = UserRepository(db)
    user = await user_repo.get_by_email(credentials.email)
    authenticated = False
    
    # Try local database authentication first
    if user and verify_password(credentials.password, user.password_hash):
        authenticated = True
    
    # If local auth failed, try Firebase Authentication
    if not authenticated:
        try:
            from app.core.firebase import FIREBASE_ENABLED
            if FIREBASE_ENABLED:
                import firebase_admin.auth as firebase_auth
                try:
                    # Verify user exists in Firebase by getting their record
                    firebase_user = firebase_auth.get_user_by_email(credentials.email)
                    
                    # Try to sign in with password using Firebase REST API
                    import httpx
                    from app.config import settings
                    
                    # Use Firebase Auth REST API to verify password
                    firebase_api_key = settings.firebase_api_key
                    if firebase_api_key:
                        async with httpx.AsyncClient() as client:
                            response = await client.post(
                                f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={firebase_api_key}",
                                json={
                                    "email": credentials.email,
                                    "password": credentials.password,
                                    "returnSecureToken": True
                                }
                            )
                            if response.status_code == 200:
                                authenticated = True
                                
                                # Auto-create user in local DB if not exists
                                if not user:
                                    from app.core.security import hash_password
                                    user = await user_repo.create(
                                        email=credentials.email,
                                        password=credentials.password,
                                        full_name=firebase_user.display_name or credentials.email.split('@')[0]
                                    )
                                    # Create default home for user
                                    from app.repositories.user_repository import HomeRepository
                                    home_repo = HomeRepository(db)
                                    await home_repo.create(
                                        user_id=user.id,
                                        name=f"{user.full_name or 'My'}'s Smart Home"
                                    )
                except Exception as e:
                    print(f"Firebase auth attempt failed: {e}")
        except ImportError:
            pass
    
    if not authenticated or not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled"
        )
    
    # Generate tokens
    access_token, access_expires = create_access_token(str(user.id))
    refresh_token, _ = create_refresh_token(str(user.id))
    
    # Calculate expires_in in seconds
    expires_in = int((access_expires - datetime.utcnow()).total_seconds())
    
    return APIResponse(
        data=TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=expires_in
        )
    )


@router.post("/refresh", response_model=APIResponse[TokenResponse])
async def refresh_token(
    token_request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Refresh access token using refresh token.
    """
    payload = decode_token(token_request.refresh_token)
    
    if not payload or payload.type != TokenType.REFRESH:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    # Verify user still exists and is active
    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(payload.sub)
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    # Generate new tokens
    access_token, access_expires = create_access_token(str(user.id))
    new_refresh_token, _ = create_refresh_token(str(user.id))
    
    expires_in = int((access_expires - datetime.utcnow()).total_seconds())
    
    return APIResponse(
        data=TokenResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
            expires_in=expires_in
        )
    )


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user)
):
    """
    Logout user (invalidate session).
    
    Note: With JWT, we rely on token expiration.
    For immediate invalidation, implement token blacklisting with Redis.
    """
    # TODO: Add token to Redis blacklist
    return APIResponse(message="Logged out successfully")


@router.get("/me", response_model=APIResponse[UserResponse])
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Get current authenticated user's profile.
    """
    return APIResponse(data=UserResponse.model_validate(current_user))


@router.post("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Change user's password.
    """
    # Verify current password
    if not verify_password(password_data.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Update password
    from app.core.security import hash_password
    user_repo = UserRepository(db)
    await user_repo.update(
        current_user.id,
        password_hash=hash_password(password_data.new_password)
    )
    
    return APIResponse(message="Password changed successfully")


@router.post("/forgot-password")
async def forgot_password(
    email: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Request password reset email.
    """
    user_repo = UserRepository(db)
    user = await user_repo.get_by_email(email)
    
    # Always return success to prevent email enumeration
    if user:
        # TODO: Generate reset token and send email
        pass
    
    return APIResponse(
        message="If an account exists with this email, you will receive reset instructions."
    )
