"""
FastAPI dependencies for request handling.
Provides authentication, database sessions, and common utilities.
"""
import logging
from typing import Optional
from fastapi import Depends, HTTPException, status, WebSocket
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis import get_redis, RedisCache
from app.core.security import decode_token, TokenType, Permission, Role, check_permission
from app.models.user import User
from app.repositories.user_repository import UserRepository


logger = logging.getLogger(__name__)

# HTTP Bearer scheme for JWT
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    token = credentials.credentials
    user_repo = UserRepository(db)
    
    # 1. Try internal JWT (primary authentication method)
    try:
        payload = decode_token(token)
        if payload and payload.type == TokenType.ACCESS:
            user = await user_repo.get_by_id(payload.sub)
            if user and user.is_active:
                return user
            elif user and not user.is_active:
                raise HTTPException(status_code=403, detail="User account is disabled")
    except HTTPException:
        raise
    except Exception as e:
        logger.debug(f"Internal JWT validation failed: {e}")

    # 2. Try Firebase JWT (optional fallback - only if Firebase is configured)
    try:
        from app.core.firebase import verify_firebase_token, FIREBASE_ENABLED
        
        if FIREBASE_ENABLED:
            firebase_payload = verify_firebase_token(token)
            
            if firebase_payload:
                email = firebase_payload.get("email")
                if not email:
                    raise HTTPException(status_code=401, detail="Firebase token missing email")

                user = await user_repo.get_by_email(email)
                
                if not user:
                    # Auto-create user from Firebase token
                    from app.core.security import hash_password
                    user = await user_repo.create(
                        email=email,
                        password=hash_password("FirebaseUser123!"),
                        full_name=firebase_payload.get("name", "Firebase User")
                    )
                    # Create a default home for the new user
                    from app.repositories.user_repository import HomeRepository
                    home_repo = HomeRepository(db)
                    await home_repo.create(user_id=user.id, name=f"{user.full_name or 'My'}'s Smart Home")

                # Ensure user has at least one home
                from app.repositories.user_repository import HomeRepository
                home_repo = HomeRepository(db)
                homes = await home_repo.get_user_homes(user.id)
                if not homes:
                    await home_repo.create(user_id=user.id, name=f"{user.full_name or 'My'}'s Smart Home")
                
                if not user.is_active:
                    raise HTTPException(status_code=403, detail="User account is disabled")
                    
                return user
    except HTTPException:
        raise
    except Exception as e:
        logger.debug(f"Firebase auth not available or failed: {e}")

    # 3. All authentication methods failed
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"}
    )


async def get_current_active_user(
    user: User = Depends(get_current_user)
) -> User:
    """Dependency to get current active verified user."""
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email not verified"
        )
    return user


def require_permission(permission: Permission):
    """
    Dependency factory that requires a specific permission.
    
    Usage:
        @router.get("/admin", dependencies=[Depends(require_permission(Permission.USER_MANAGE))])
    """
    async def permission_checker(
        user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        # For simplicity, we're checking against user's default role
        # In production, check against home membership role
        user_role = getattr(user, 'default_role', Role.MEMBER)
        
        if not check_permission(user_role, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission.value}"
            )
        return user
    
    return permission_checker


async def get_cache(
    redis_client = Depends(get_redis)
) -> RedisCache:
    """Dependency to get Redis cache instance."""
    return RedisCache(redis_client)


async def get_websocket_user(
    websocket: WebSocket,
    token: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """
    Get user from WebSocket connection.
    Token should be passed as query parameter.
    """
    if not token:
        return None
    
    payload = decode_token(token)
    if not payload or payload.type != TokenType.ACCESS:
        return None
    
    user_repo = UserRepository(db)
    return await user_repo.get_by_id(payload.sub)
