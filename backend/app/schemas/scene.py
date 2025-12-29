"""
Scene schemas.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field


class SceneActionSchema(BaseModel):
    """Schema for a single scene action."""
    device_id: UUID
    state: Dict[str, Any] = Field(..., description="Target state for the device (isOn, brightness, temperature, etc.)")


class SceneBase(BaseModel):
    """Base scene schema."""
    name: str = Field(..., max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    icon: Optional[str] = Field(None, max_length=50)
    is_favorite: bool = False


class SceneCreate(SceneBase):
    """Scene creation request."""
    home_id: UUID
    actions: List[SceneActionSchema] = []


class SceneUpdate(BaseModel):
    """Scene update request."""
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    icon: Optional[str] = Field(None, max_length=50)
    actions: Optional[List[SceneActionSchema]] = None
    is_favorite: Optional[bool] = None


class SceneResponse(SceneBase):
    """Scene response."""
    id: UUID
    home_id: UUID
    created_by: Optional[UUID] = None
    actions: List[Dict[str, Any]] = []
    last_activated_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class SceneActivationResponse(BaseModel):
    """Response after scene activation."""
    scene_id: UUID
    scene_name: str
    devices_affected: int
    success_count: int
    failure_count: int
    errors: List[Dict[str, str]] = []
    activated_at: datetime
