"""
Room management endpoints.
"""
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.repositories.user_repository import HomeRepository
from app.repositories.room_repository import RoomRepository
from app.repositories.device_repository import DeviceRepository
from app.models.user import User
from app.schemas.room import (
    RoomCreate, RoomUpdate, RoomResponse, RoomWithDevicesResponse
)
from app.schemas.common import APIResponse

router = APIRouter()


@router.get("", response_model=APIResponse[List[RoomResponse]])
async def list_rooms(
    home_id: UUID = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all rooms in a home."""
    home_repo = HomeRepository(db)
    room_repo = RoomRepository(db)
    
    # Check access
    role = await home_repo.get_user_role(home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home not found"
        )
    
    rooms = await room_repo.get_home_rooms(home_id)
    
    return APIResponse(data=[RoomResponse.model_validate(r) for r in rooms])


@router.post("", response_model=APIResponse[RoomResponse], status_code=201)
async def create_room(
    room_data: RoomCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new room."""
    home_repo = HomeRepository(db)
    room_repo = RoomRepository(db)
    
    # Check access (must be owner or admin)
    role = await home_repo.get_user_role(room_data.home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    room = await room_repo.create(
        home_id=room_data.home_id,
        name=room_data.name,
        room_type=room_data.room_type,
        icon=room_data.icon,
        floor=room_data.floor
    )
    
    return APIResponse(
        data=RoomResponse.model_validate(room),
        message="Room created successfully"
    )


@router.get("/{room_id}", response_model=APIResponse[RoomWithDevicesResponse])
async def get_room(
    room_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get room details with devices."""
    home_repo = HomeRepository(db)
    room_repo = RoomRepository(db)
    device_repo = DeviceRepository(db)
    
    room_data = await room_repo.get_room_with_devices(room_id)
    if not room_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )
    
    room = room_data["room"]
    
    # Check access
    role = await home_repo.get_user_role(room.home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )
    
    # Format device data
    devices = [
        {
            "id": str(d.id),
            "name": d.name,
            "type": d.device_type,
            "icon": d.metadata.get("icon", "device"),
            "state": {
                "isOn": d.is_on,
                "isOnline": d.status == "online"
            }
        }
        for d in room_data["devices"]
    ]
    
    return APIResponse(
        data=RoomWithDevicesResponse(
            id=room.id,
            home_id=room.home_id,
            name=room.name,
            slug=room.slug,
            room_type=room.room_type,
            icon=room.icon,
            floor=room.floor,
            created_at=room.created_at,
            updated_at=room.updated_at,
            device_count=room_data["device_count"],
            active_devices=room_data["active_devices"],
            devices=devices
        )
    )


@router.patch("/{room_id}", response_model=APIResponse[RoomResponse])
async def update_room(
    room_id: UUID,
    update_data: RoomUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update room details."""
    home_repo = HomeRepository(db)
    room_repo = RoomRepository(db)
    
    room = await room_repo.get_by_id(room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )
    
    # Check access
    role = await home_repo.get_user_role(room.home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    updated = await room_repo.update(
        room_id,
        **update_data.model_dump(exclude_none=True)
    )
    
    return APIResponse(
        data=RoomResponse.model_validate(updated),
        message="Room updated successfully"
    )


@router.delete("/{room_id}")
async def delete_room(
    room_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a room."""
    home_repo = HomeRepository(db)
    room_repo = RoomRepository(db)
    
    room = await room_repo.get_by_id(room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )
    
    # Check access (must be owner or admin)
    role = await home_repo.get_user_role(room.home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    await room_repo.delete(room_id)
    
    return APIResponse(message="Room deleted successfully")


@router.get("/{room_id}/devices", response_model=APIResponse[List[dict]])
async def get_room_devices(
    room_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all devices in a room."""
    home_repo = HomeRepository(db)
    room_repo = RoomRepository(db)
    
    room_data = await room_repo.get_room_with_devices(room_id)
    if not room_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )
    
    room = room_data["room"]
    
    # Check access
    role = await home_repo.get_user_role(room.home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )
    
    devices = [
        {
            "id": str(d.id),
            "deviceId": d.mqtt_topic.split("/")[-1] if d.mqtt_topic else str(d.id)[:8],
            "name": d.name,
            "type": d.device_type,
            "icon": d.metadata.get("icon", "device"),
            "state": {
                "isOn": d.is_on,
                "brightness": d.metadata.get("brightness"),
                "temperature": d.metadata.get("temperature"),
                "mode": d.metadata.get("mode"),
                "isOnline": d.status == "online",
                "lastSeen": d.last_seen_at.isoformat() if d.last_seen_at else None
            }
        }
        for d in room_data["devices"]
    ]
    
    return APIResponse(data=devices)
