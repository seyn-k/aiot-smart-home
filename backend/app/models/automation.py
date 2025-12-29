"""
Automation rules and logs database models.
"""
import uuid
from datetime import datetime
from typing import Optional, List
from enum import Enum as PyEnum

from sqlalchemy import (
    String, Boolean, DateTime, ForeignKey, Text, Enum, Integer, JSON
)
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TriggerType(str, PyEnum):
    """Types of automation triggers."""
    TIME = "time"           # Time-based scheduling
    SCHEDULE = "schedule"   # Cron-based scheduling
    PATTERN = "pattern"     # Usage pattern based
    THRESHOLD = "threshold" # Energy threshold based
    PRESENCE = "presence"   # User presence detection
    SENSOR = "sensor"       # Sensor value trigger
    DEVICE_STATE = "device_state"  # Device state change
    GEOFENCE = "geofence"   # Location-based trigger
    AI_PREDICTION = "ai_prediction"  # AI model prediction
    MANUAL = "manual"       # Manual trigger only


class ActionType(str, PyEnum):
    """Types of automation actions."""
    TURN_ON = "turn_on"
    TURN_OFF = "turn_off"
    TOGGLE = "toggle"
    SET_LEVEL = "set_level"
    SET_VALUE = "set_value"
    NOTIFY = "notify"
    SCENE = "scene"
    CUSTOM = "custom"


class AutomationRule(Base):
    """Automation rule definition."""
    
    __tablename__ = "automation_rules"
    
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
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    
    # Trigger configuration
    trigger_type: Mapped[str] = mapped_column(
        Enum(TriggerType, name="trigger_type"),
        nullable=False
    )
    trigger_config: Mapped[dict] = mapped_column(JSON, nullable=False)
    # Example trigger_config for AI prediction:
    # {
    #   "model_id": "usage_pattern_v1",
    #   "confidence_threshold": 0.85,
    #   "prediction_type": "user_absence"
    # }
    
    # Action configuration
    action_type: Mapped[str] = mapped_column(
        Enum(ActionType, name="action_type"),
        nullable=False
    )
    action_config: Mapped[dict] = mapped_column(JSON, nullable=False)
    # Example action_config:
    # {
    #   "notify_user": true,
    #   "allow_override": true,
    #   "delay_seconds": 0
    # }
    
    # Target devices (stored as UUID array)
    target_device_ids: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        nullable=False
    )
    
    # Rule settings
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    priority: Mapped[int] = mapped_column(Integer, default=0)
    
    # Timestamps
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
    home: Mapped["Home"] = relationship("Home", back_populates="automation_rules")
    logs: Mapped[List["AutomationLog"]] = relationship(
        "AutomationLog", 
        back_populates="rule",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<AutomationRule {self.name}>"


class AutomationLog(Base):
    """Log of automation rule executions."""
    
    __tablename__ = "automation_logs"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    rule_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("automation_rules.id", ondelete="SET NULL"),
        index=True
    )
    device_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("devices.id", ondelete="SET NULL"),
        index=True
    )
    action_type: Mapped[str] = mapped_column(
        Enum(ActionType, name="action_type"),
        nullable=False
    )
    trigger_reason: Mapped[Optional[str]] = mapped_column(Text)
    was_successful: Mapped[bool] = mapped_column(Boolean, nullable=False)
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    executed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow,
        index=True
    )
    
    # Relationships
    rule: Mapped[Optional["AutomationRule"]] = relationship(
        "AutomationRule", 
        back_populates="logs"
    )
    
    def __repr__(self) -> str:
        return f"<AutomationLog {self.id} action={self.action_type}>"


# Import for relationship reference
from app.models.user import Home
