"""
Room schemas.
"""
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field


class RoomType(str):
    """Room types."""
    LIVING_ROOM = "living_room"
    BEDROOM = "bedroom"
    KITCHEN = "kitchen"
    BATHROOM = "bathroom"
    GARAGE = "garage"
    OFFICE = "office"
    OUTDOOR = "outdoor"
    OTHER = "other"


class RoomBase(BaseModel):
    """Base room schema."""
    name: str = Field(..., max_length=100)
    slug: Optional[str] = Field(None, max_length=100)
    room_type: str = Field(default="other", max_length=50)
    icon: Optional[str] = Field(None, max_length=50)
    floor: int = Field(default=0)


class RoomCreate(RoomBase):
    """Room creation request."""
    home_id: UUID


class RoomUpdate(BaseModel):
    """Room update request."""
    name: Optional[str] = Field(None, max_length=100)
    room_type: Optional[str] = Field(None, max_length=50)
    icon: Optional[str] = Field(None, max_length=50)
    floor: Optional[int] = None


class RoomResponse(RoomBase):
    """Room response."""
    id: UUID
    home_id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class RoomWithDevicesResponse(RoomResponse):
    """Room response with devices included."""
    device_count: int = 0
    active_devices: int = 0
    devices: List[dict] = []
