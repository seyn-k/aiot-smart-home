"""
Activity Log database model.
Tracks all system activities for audit and display.
"""
import uuid
from datetime import datetime
from typing import Optional
from enum import Enum as PyEnum

from sqlalchemy import String, DateTime, ForeignKey, JSON, Boolean, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class LogType(str, PyEnum):
    """Types of activity logs."""
    INFO = "info"
    WARNING = "warning"
    SUCCESS = "success"
    ERROR = "error"


class LogCategory(str, PyEnum):
    """Categories for activity logs."""
    DEVICE = "device"
    AUTOMATION = "automation"
    SECURITY = "security"
    SYSTEM = "system"
    AI = "ai"
    USER = "user"
    ENERGY = "energy"


class ActivityLog(Base):
    """Activity log model - tracks all system events."""
    
    __tablename__ = "activity_logs"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    home_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("homes.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    log_type: Mapped[str] = mapped_column(String(20), default=LogType.INFO)
    category: Mapped[str] = mapped_column(String(30), default=LogCategory.SYSTEM)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    device_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("devices.id", ondelete="SET NULL"),
        nullable=True
    )
    automation_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("automation_rules.id", ondelete="SET NULL"),
        nullable=True
    )
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow,
        index=True
    )
    
    # Relationships
    home: Mapped["Home"] = relationship("Home")
    device: Mapped[Optional["Device"]] = relationship("Device")
    user: Mapped[Optional["User"]] = relationship("User")
    
    def __repr__(self) -> str:
        return f"<ActivityLog {self.category}: {self.message[:50]}>"


# Import for relationship references
from app.models.user import Home, User
from app.models.device import Device
