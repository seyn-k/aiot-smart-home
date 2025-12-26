"""
Automation and AI prediction schemas.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from enum import Enum
from pydantic import BaseModel, Field


class TriggerType(str, Enum):
    """Types of automation triggers."""
    TIME = "time"
    PATTERN = "pattern"
    THRESHOLD = "threshold"
    PRESENCE = "presence"
    AI_PREDICTION = "ai_prediction"


class ActionType(str, Enum):
    """Types of automation actions."""
    TURN_ON = "turn_on"
    TURN_OFF = "turn_off"
    SET_LEVEL = "set_level"
    NOTIFY = "notify"
    SCENE = "scene"


class PredictionStatus(str, Enum):
    """Status of an AI prediction."""
    PENDING = "pending"
    APPLIED = "applied"
    REJECTED = "rejected"
    EXPIRED = "expired"


# Automation Rule Schemas
class AutomationRuleBase(BaseModel):
    """Base automation rule schema."""
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    trigger_type: TriggerType
    trigger_config: Dict[str, Any]
    action_type: ActionType
    action_config: Dict[str, Any]
    target_device_ids: List[UUID]
    priority: int = Field(default=0, ge=-100, le=100)


class AutomationRuleCreate(AutomationRuleBase):
    """Automation rule creation request."""
    home_id: UUID


class AutomationRuleUpdate(BaseModel):
    """Automation rule update request."""
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    trigger_config: Optional[Dict[str, Any]] = None
    action_config: Optional[Dict[str, Any]] = None
    target_device_ids: Optional[List[UUID]] = None
    priority: Optional[int] = Field(None, ge=-100, le=100)
    is_enabled: Optional[bool] = None


class AutomationRuleResponse(BaseModel):
    """Automation rule response."""
    id: UUID
    home_id: UUID
    name: str
    description: Optional[str]
    trigger_type: TriggerType
    trigger_config: Dict[str, Any]
    action_type: ActionType
    action_config: Dict[str, Any]
    target_device_ids: List[str]
    is_enabled: bool
    priority: int
    created_at: datetime
    updated_at: datetime
    execution_count: Optional[int] = None
    last_executed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class AutomationLogResponse(BaseModel):
    """Automation execution log response."""
    id: UUID
    rule_id: Optional[UUID]
    rule_name: Optional[str] = None
    device_id: Optional[UUID]
    device_name: Optional[str] = None
    action_type: ActionType
    trigger_reason: Optional[str]
    was_successful: bool
    error_message: Optional[str]
    executed_at: datetime
    
    class Config:
        from_attributes = True


# AI Prediction Schemas
class AIPredictionResponse(BaseModel):
    """AI prediction response."""
    id: UUID
    device_id: UUID
    device_name: Optional[str] = None
    predicted_action: ActionType
    confidence_score: float = Field(..., ge=0, le=1)
    predicted_for: datetime
    reasoning: Optional[Dict[str, Any]]
    status: PredictionStatus
    user_feedback: Optional[int] = Field(None, ge=-1, le=1)
    created_at: datetime
    
    class Config:
        from_attributes = True


class PredictionFeedback(BaseModel):
    """User feedback for an AI prediction."""
    rating: int = Field(..., ge=-1, le=1, description="-1=bad, 0=neutral, 1=good")
    comment: Optional[str] = Field(None, max_length=500)


class UsagePatternResponse(BaseModel):
    """Device usage pattern response."""
    device_id: UUID
    device_name: Optional[str] = None
    day_of_week: int = Field(..., ge=0, le=6)
    hour_of_day: int = Field(..., ge=0, le=23)
    usage_probability: float = Field(..., ge=0, le=1)
    avg_duration_minutes: Optional[int]
    avg_power_watts: Optional[float]
    pattern_strength: float = Field(..., ge=0, le=1)
    sample_count: int
    
    class Config:
        from_attributes = True


class AIInsight(BaseModel):
    """AI-generated insight."""
    type: str  # "recommendation", "anomaly", "trend"
    title: str
    message: str
    device_id: Optional[UUID] = None
    potential_savings_kwh: Optional[float] = None
    confidence: float = Field(..., ge=0, le=1)
    created_at: datetime


class AIInsightsResponse(BaseModel):
    """Collection of AI insights."""
    insights: List[AIInsight]
    generated_at: datetime
