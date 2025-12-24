"""
Security utilities for authentication and authorization.
Includes password hashing, JWT token management, and RBAC.
"""
from datetime import datetime, timedelta
from typing import Optional, Tuple
from enum import Enum

from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from app.config import settings


# Password hashing context using Argon2 (fallback to bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TokenType(str, Enum):
    ACCESS = "access"
    REFRESH = "refresh"


class TokenPayload(BaseModel):
    """JWT token payload structure."""
    sub: str  # User ID
    type: TokenType
    exp: datetime
    iat: datetime


class Permission(str, Enum):
    """System permissions."""
    # Device permissions
    DEVICE_READ = "device:read"
    DEVICE_CONTROL = "device:control"
    DEVICE_CREATE = "device:create"
    DEVICE_DELETE = "device:delete"
    
    # Automation permissions
    AUTOMATION_READ = "automation:read"
    AUTOMATION_CREATE = "automation:create"
    AUTOMATION_MODIFY = "automation:modify"
    
    # Energy permissions
    ENERGY_READ = "energy:read"
    ENERGY_EXPORT = "energy:export"
    
    # Admin permissions
    USER_MANAGE = "user:manage"
    HOME_MANAGE = "home:manage"
    AI_RETRAIN = "ai:retrain"


class Role(str, Enum):
    """User roles in a home."""
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"
    GUEST = "guest"


# Role permission mapping
ROLE_PERMISSIONS = {
    Role.OWNER: set(Permission),
    Role.ADMIN: {
        Permission.DEVICE_READ, Permission.DEVICE_CONTROL,
        Permission.DEVICE_CREATE, Permission.DEVICE_DELETE,
        Permission.AUTOMATION_READ, Permission.AUTOMATION_CREATE,
        Permission.AUTOMATION_MODIFY, Permission.ENERGY_READ,
        Permission.ENERGY_EXPORT, Permission.HOME_MANAGE
    },
    Role.MEMBER: {
        Permission.DEVICE_READ, Permission.DEVICE_CONTROL,
        Permission.AUTOMATION_READ, Permission.ENERGY_READ
    },
    Role.GUEST: {
        Permission.DEVICE_READ
    }
}


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def create_access_token(user_id: str) -> Tuple[str, datetime]:
    """
    Create a JWT access token.
    
    Returns:
        Tuple of (token, expiration_datetime)
    """
    expires = datetime.utcnow() + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    payload = {
        "sub": str(user_id),
        "type": TokenType.ACCESS.value,
        "exp": expires,
        "iat": datetime.utcnow()
    }
    token = jwt.encode(
        payload, 
        settings.jwt_secret_key, 
        algorithm=settings.jwt_algorithm
    )
    return token, expires


def create_refresh_token(user_id: str) -> Tuple[str, datetime]:
    """
    Create a JWT refresh token.
    
    Returns:
        Tuple of (token, expiration_datetime)
    """
    expires = datetime.utcnow() + timedelta(
        days=settings.refresh_token_expire_days
    )
    payload = {
        "sub": str(user_id),
        "type": TokenType.REFRESH.value,
        "exp": expires,
        "iat": datetime.utcnow()
    }
    token = jwt.encode(
        payload, 
        settings.jwt_secret_key, 
        algorithm=settings.jwt_algorithm
    )
    return token, expires


def decode_token(token: str) -> Optional[TokenPayload]:
    """
    Decode and validate a JWT token.
    
    Returns:
        TokenPayload if valid, None if invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        return TokenPayload(
            sub=payload["sub"],
            type=payload["type"],
            exp=datetime.fromtimestamp(payload["exp"]),
            iat=datetime.fromtimestamp(payload["iat"])
        )
    except JWTError:
        return None


def check_permission(role: Role, permission: Permission) -> bool:
    """Check if a role has a specific permission."""
    return permission in ROLE_PERMISSIONS.get(role, set())


def get_role_permissions(role: Role) -> set:
    """Get all permissions for a role."""
    return ROLE_PERMISSIONS.get(role, set())
