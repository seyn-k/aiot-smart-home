"""
FastAPI dependencies for request handling.
Provides authentication, database sessions, and common utilities.
"""
from typing import Optional
from fastapi import Depends, HTTPException, status, WebSocket
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis import get_redis, RedisCache
from app.core.security import decode_token, TokenType, Permission, Role, check_permission
from app.models.user import User
from app.repositories.user_repository import UserRepository


# HTTP Bearer scheme for JWT
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Dependency to get the current authenticated user.
    Validates JWT token and retrieves user from database.
    """
    token = credentials.credentials
    payload = decode_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    if payload.type != TokenType.ACCESS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(payload.sub)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )
    
    return user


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
