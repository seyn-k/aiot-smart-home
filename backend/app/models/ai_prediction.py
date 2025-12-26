"""
AI/ML related database models.
Includes AI models, predictions, and usage patterns.
"""
import uuid
from datetime import datetime
from typing import Optional
from enum import Enum as PyEnum

from sqlalchemy import (
    String, Boolean, DateTime, ForeignKey, Text, Enum, Integer, Float, JSON,
    CheckConstraint, UniqueConstraint
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.automation import ActionType


class PredictionStatus(str, PyEnum):
    """Status of an AI prediction."""
    PENDING = "pending"
    APPLIED = "applied"
    REJECTED = "rejected"
    EXPIRED = "expired"


class AIModel(Base):
    """AI/ML model registry."""
    
    __tablename__ = "ai_models"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    version: Mapped[str] = mapped_column(String(20), nullable=False)
    model_type: Mapped[str] = mapped_column(String(50), nullable=False)
    # e.g., "usage_pattern", "energy_prediction", "presence_detection"
    
    model_path: Mapped[str] = mapped_column(Text, nullable=False)
    accuracy_score: Mapped[Optional[float]] = mapped_column(Float)
    training_metadata: Mapped[Optional[dict]] = mapped_column(JSON)
    # e.g., {"epochs": 50, "training_samples": 10000, "val_accuracy": 0.92}
    
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow
    )
    
    # Unique constraint on name + version
    __table_args__ = (
        UniqueConstraint('name', 'version', name='uq_model_name_version'),
    )
    
    # Relationships
    predictions: Mapped[list["AIPrediction"]] = relationship(
        "AIPrediction", 
        back_populates="model"
    )
    
    def __repr__(self) -> str:
        return f"<AIModel {self.name} v{self.version}>"


class AIPrediction(Base):
    """AI model predictions for device actions."""
    
    __tablename__ = "ai_predictions"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    model_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("ai_models.id", ondelete="SET NULL"),
        index=True
    )
    device_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("devices.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    predicted_action: Mapped[str] = mapped_column(
        Enum(ActionType, name="action_type"),
        nullable=False
    )
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    predicted_for: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        nullable=False,
        index=True
    )
    
    reasoning: Mapped[Optional[dict]] = mapped_column(JSON)
    # e.g., {"top_features": ["hour_of_day", "day_of_week"], "similar_past_actions": 5}
    
    status: Mapped[str] = mapped_column(
        Enum(PredictionStatus, name="prediction_status"),
        default=PredictionStatus.PENDING
    )
    
    # User feedback: -1 (bad), 0 (neutral), 1 (good)
    user_feedback: Mapped[Optional[int]] = mapped_column(Integer)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow
    )
    
    # Constraints
    __table_args__ = (
        CheckConstraint(
            'confidence_score >= 0 AND confidence_score <= 1',
            name='check_confidence_range'
        ),
        CheckConstraint(
            'user_feedback >= -1 AND user_feedback <= 1',
            name='check_feedback_range'
        ),
    )
    
    # Relationships
    model: Mapped[Optional["AIModel"]] = relationship(
        "AIModel", 
        back_populates="predictions"
    )
    device: Mapped["Device"] = relationship(
        "Device", 
        back_populates="predictions"
    )
    
    def __repr__(self) -> str:
        return f"<AIPrediction {self.predicted_action} conf={self.confidence_score}>"


class UsagePattern(Base):
    """Learned usage patterns for devices."""
    
    __tablename__ = "usage_patterns"
    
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
    device_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("devices.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Pattern dimensions
    day_of_week: Mapped[int] = mapped_column(Integer, nullable=False)
    # 0 = Monday, 6 = Sunday
    hour_of_day: Mapped[int] = mapped_column(Integer, nullable=False)
    # 0-23
    
    # Pattern metrics
    avg_usage_probability: Mapped[Optional[float]] = mapped_column(Float)
    avg_duration_minutes: Mapped[Optional[int]] = mapped_column(Integer)
    avg_power_watts: Mapped[Optional[float]] = mapped_column(Float)
    pattern_strength: Mapped[Optional[float]] = mapped_column(Float)
    # Confidence in this pattern (0-1)
    
    sample_count: Mapped[int] = mapped_column(Integer, default=0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    
    # Constraints
    __table_args__ = (
        CheckConstraint(
            'day_of_week >= 0 AND day_of_week <= 6',
            name='check_day_of_week'
        ),
        CheckConstraint(
            'hour_of_day >= 0 AND hour_of_day <= 23',
            name='check_hour_of_day'
        ),
        UniqueConstraint(
            'device_id', 'day_of_week', 'hour_of_day',
            name='uq_device_day_hour'
        ),
    )
    
    def __repr__(self) -> str:
        return f"<UsagePattern device={self.device_id} day={self.day_of_week} hour={self.hour_of_day}>"


# Import for relationship reference
from app.models.device import Device
