"""
Room repository for database operations.
"""
from typing import Optional, List
from uuid import UUID
import re

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.room import Room
from app.models.device import Device


class RoomRepository:
    """Repository for Room database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    def _generate_slug(self, name: str) -> str:
        """Generate a URL-friendly slug from room name."""
        slug = name.lower().strip()
        slug = re.sub(r'[^\w\s-]', '', slug)
        slug = re.sub(r'[\s_]+', '-', slug)
        return slug
    
    async def create(
        self,
        home_id: UUID,
        name: str,
        room_type: str = "other",
        icon: Optional[str] = None,
        floor: int = 0
    ) -> Room:
        """Create a new room."""
        slug = self._generate_slug(name)
        
        room = Room(
            home_id=home_id,
            name=name,
            slug=slug,
            room_type=room_type,
            icon=icon,
            floor=floor
        )
        
        self.db.add(room)
        await self.db.commit()
        await self.db.refresh(room)
        
        return room
    
    async def get_by_id(self, room_id: UUID) -> Optional[Room]:
        """Get room by ID."""
        result = await self.db.execute(
            select(Room).where(Room.id == room_id)
        )
        return result.scalar_one_or_none()
    
    async def get_home_rooms(self, home_id: UUID) -> List[Room]:
        """Get all rooms for a home."""
        result = await self.db.execute(
            select(Room)
            .where(Room.home_id == home_id)
            .order_by(Room.floor, Room.name)
        )
        return result.scalars().all()
    
    async def get_room_with_devices(self, room_id: UUID) -> dict:
        """Get room with device details."""
        room = await self.get_by_id(room_id)
        if not room:
            return None
        
        # Get devices in this room (by matching room name/slug)
        result = await self.db.execute(
            select(Device)
            .where(
                and_(
                    Device.home_id == room.home_id,
                    Device.room == room.name
                )
            )
        )
        devices = result.scalars().all()
        
        return {
            "room": room,
            "devices": devices,
            "device_count": len(devices),
            "active_devices": sum(1 for d in devices if d.is_on)
        }
    
    async def update(
        self,
        room_id: UUID,
        **kwargs
    ) -> Optional[Room]:
        """Update room fields."""
        room = await self.get_by_id(room_id)
        if not room:
            return None
        
        # Update slug if name is changed
        if "name" in kwargs and kwargs["name"]:
            kwargs["slug"] = self._generate_slug(kwargs["name"])
        
        for field, value in kwargs.items():
            if value is not None and hasattr(room, field):
                setattr(room, field, value)
        
        await self.db.commit()
        await self.db.refresh(room)
        
        return room
    
    async def delete(self, room_id: UUID) -> bool:
        """Delete a room."""
        room = await self.get_by_id(room_id)
        if not room:
            return False
        
        await self.db.delete(room)
        await self.db.commit()
        return True
