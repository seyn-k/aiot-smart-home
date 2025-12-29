"""
Activity Log schemas.
"""
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID
from enum import Enum
from pydantic import BaseModel, Field


class LogType(str, Enum):
    """Log types."""
    INFO = "info"
    WARNING = "warning"
    SUCCESS = "success"
    ERROR = "error"


class LogCategory(str, Enum):
    """Log categories."""
    DEVICE = "device"
    AUTOMATION = "automation"
    SECURITY = "security"
    SYSTEM = "system"
    AI = "ai"
    USER = "user"
    ENERGY = "energy"


class ActivityLogBase(BaseModel):
    """Base activity log schema."""
    log_type: LogType = LogType.INFO
    category: LogCategory = LogCategory.SYSTEM
    message: str = Field(..., min_length=1)
    details: Dict[str, Any] = {}


class ActivityLogCreate(ActivityLogBase):
    """Activity log creation request."""
    home_id: UUID
    device_id: Optional[UUID] = None
    automation_id: Optional[UUID] = None
    user_id: Optional[UUID] = None


class ActivityLogResponse(ActivityLogBase):
    """Activity log response."""
    id: UUID
    home_id: UUID
    device_id: Optional[UUID] = None
    automation_id: Optional[UUID] = None
    user_id: Optional[UUID] = None
    is_read: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True


class ActivityLogListResponse(BaseModel):
    """Response for listing activity logs."""
    logs: List[ActivityLogResponse]
    total: int
    unread_count: int
    page: int
    page_size: int


class UnreadCountResponse(BaseModel):
    """Response for unread logs count."""
    unread_count: int
    by_category: Dict[str, int] = {}
