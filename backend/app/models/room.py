"""
Room database model.
Represents physical rooms in a smart home.
"""
import uuid
from datetime import datetime
from typing import Optional, List
from enum import Enum as PyEnum

from sqlalchemy import String, DateTime, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class RoomType(str, PyEnum):
    """Types of rooms in a smart home."""
    LIVING_ROOM = "living_room"
    BEDROOM = "bedroom"
    KITCHEN = "kitchen"
    BATHROOM = "bathroom"
    GARAGE = "garage"
    OFFICE = "office"
    OUTDOOR = "outdoor"
    OTHER = "other"


class Room(Base):
    """Room model - represents a physical room in a home."""
    
    __tablename__ = "rooms"
    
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
    slug: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    room_type: Mapped[str] = mapped_column(String(50), default=RoomType.OTHER)
    icon: Mapped[Optional[str]] = mapped_column(String(50))
    floor: Mapped[int] = mapped_column(Integer, default=0)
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
    home: Mapped["Home"] = relationship("Home", back_populates="rooms")
    
    def __repr__(self) -> str:
        return f"<Room {self.name}>"


# Import for relationship references
from app.models.user import Home
