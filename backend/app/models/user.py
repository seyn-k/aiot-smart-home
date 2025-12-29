"""
User-related database models.
Includes User, Home, UserSession, and HomeMembership.
"""
import uuid
from datetime import datetime
from typing import Optional, List
from enum import Enum as PyEnum

from sqlalchemy import (
    String, Boolean, DateTime, ForeignKey, Text, Enum, JSON
)
from sqlalchemy.dialects.postgresql import UUID, INET
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.security import Role


class User(Base):
    """User account model."""
    
    __tablename__ = "users"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(
        String(255), 
        unique=True, 
        nullable=False,
        index=True
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(100))
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    timezone: Mapped[str] = mapped_column(String(50), default="UTC")
    notification_preferences: Mapped[dict] = mapped_column(
        JSON, 
        default=dict,
        server_default="{}"
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    
    # Relationships
    homes: Mapped[List["Home"]] = relationship(
        "Home", 
        back_populates="owner",
        cascade="all, delete-orphan"
    )
    sessions: Mapped[List["UserSession"]] = relationship(
        "UserSession", 
        back_populates="user",
        cascade="all, delete-orphan"
    )
    memberships: Mapped[List["HomeMembership"]] = relationship(
        "HomeMembership",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<User {self.email}>"


class Home(Base):
    """Smart home model - represents a physical home/location."""
    
    __tablename__ = "homes"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[Optional[str]] = mapped_column(Text)
    latitude: Mapped[Optional[float]] = mapped_column()
    longitude: Mapped[Optional[float]] = mapped_column()
    timezone: Mapped[Optional[str]] = mapped_column(String(50))
    settings: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow
    )
    
    # Relationships
    owner: Mapped["User"] = relationship("User", back_populates="homes")
    devices: Mapped[List["Device"]] = relationship(
        "Device", 
        back_populates="home",
        cascade="all, delete-orphan"
    )
    automation_rules: Mapped[List["AutomationRule"]] = relationship(
        "AutomationRule", 
        back_populates="home",
        cascade="all, delete-orphan"
    )
    members: Mapped[List["HomeMembership"]] = relationship(
        "HomeMembership",
        back_populates="home",
        cascade="all, delete-orphan"
    )
    rooms: Mapped[List["Room"]] = relationship(
        "Room",
        back_populates="home",
        cascade="all, delete-orphan"
    )
    scenes: Mapped[List["Scene"]] = relationship(
        "Scene",
        back_populates="home",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Home {self.name}>"


class HomeMembership(Base):
    """Represents a user's membership in a home with a specific role."""
    
    __tablename__ = "home_memberships"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    home_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("homes.id", ondelete="CASCADE"),
        nullable=False
    )
    role: Mapped[str] = mapped_column(
        Enum(Role, name="user_role"),
        default=Role.MEMBER
    )
    invited_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow
    )
    accepted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="memberships")
    home: Mapped["Home"] = relationship("Home", back_populates="members")
    
    def __repr__(self) -> str:
        return f"<HomeMembership user={self.user_id} home={self.home_id}>"


class UserSession(Base):
    """User session for tracking active logins."""
    
    __tablename__ = "user_sessions"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    token_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    device_info: Mapped[Optional[dict]] = mapped_column(JSON)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45))
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="sessions")
    
    def __repr__(self) -> str:
        return f"<UserSession {self.id}>"


# Import for relationship references
from app.models.device import Device
from app.models.automation import AutomationRule
from app.models.room import Room
from app.models.scene import Scene

