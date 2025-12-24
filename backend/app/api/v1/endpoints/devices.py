"""
Device management and control endpoints.
"""
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, get_cache
from app.core.redis import RedisCache
from app.repositories.user_repository import HomeRepository
from app.repositories.device_repository import DeviceRepository
from app.models.device import DeviceType, DeviceStatus
from app.models.user import User
from app.schemas.device import (
    DeviceCreate, DeviceUpdate, DeviceResponse, DeviceRegistrationResponse,
    DeviceControlRequest, DeviceControlResponse, DeviceStatusResponse,
    DeviceAction
)
from app.schemas.common import APIResponse
from app.services.mqtt_service import mqtt_manager

router = APIRouter()


@router.get("", response_model=APIResponse[List[DeviceResponse]])
async def list_devices(
    home_id: Optional[UUID] = Query(None),
    device_type: Optional[DeviceType] = Query(None),
    status: Optional[DeviceStatus] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all devices the user has access to.
    Optionally filter by home, device type, or status.
    """
    home_repo = HomeRepository(db)
    device_repo = DeviceRepository(db)
    
    # Get user's homes
    homes = await home_repo.get_user_homes(current_user.id)
    home_ids = [h.id for h in homes]
    
    if home_id:
        if home_id not in home_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Home not found"
            )
        home_ids = [home_id]
    
    all_devices = []
    for hid in home_ids:
        devices = await device_repo.get_home_devices(
            home_id=hid,
            device_type=device_type,
            status=status
        )
        all_devices.extend(devices)
    
    return APIResponse(
        data=[DeviceResponse.model_validate(d) for d in all_devices]
    )


@router.post("", response_model=APIResponse[DeviceRegistrationResponse], status_code=201)
async def register_device(
    device_data: DeviceCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new IoT device.
    
    Returns device info and MQTT credentials (shown only once).
    """
    home_repo = HomeRepository(db)
    device_repo = DeviceRepository(db)
    
    # Check home access
    role = await home_repo.get_user_role(device_data.home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to add devices"
        )
    
    # Check MAC address uniqueness
    if device_data.mac_address:
        existing = await device_repo.get_by_mac_address(device_data.mac_address)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Device with this MAC address already registered"
            )
    
    # Create device with credentials
    device, secret = await device_repo.create(
        home_id=device_data.home_id,
        device_type=device_data.device_type,
        name=device_data.name,
        manufacturer=device_data.manufacturer,
        model=device_data.model,
        mac_address=device_data.mac_address,
        power_rating_watts=device_data.power_rating_watts,
        room=device_data.room,
        metadata=device_data.metadata
    )
    
    return APIResponse(
        data=DeviceRegistrationResponse(
            device=DeviceResponse.model_validate(device),
            mqtt_credentials={
                "broker_host": "mqtt.smarthome.example.com",
                "broker_port": "8883",
                "client_id": device.credentials.client_id,
                "username": str(device.id),
                "password": secret,  # Only shown once!
                "topic_prefix": device.mqtt_topic
            }
        ),
        message="Device registered. Save the MQTT credentials - they won't be shown again!"
    )


@router.get("/{device_id}", response_model=APIResponse[DeviceResponse])
async def get_device(
    device_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get device details by ID.
    """
    device_repo = DeviceRepository(db)
    home_repo = HomeRepository(db)
    
    device = await device_repo.get_by_id(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Check access
    role = await home_repo.get_user_role(device.home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    return APIResponse(data=DeviceResponse.model_validate(device))


@router.patch("/{device_id}", response_model=APIResponse[DeviceResponse])
async def update_device(
    device_id: UUID,
    update_data: DeviceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update device details.
    """
    device_repo = DeviceRepository(db)
    home_repo = HomeRepository(db)
    
    device = await device_repo.get_by_id(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Check access
    role = await home_repo.get_user_role(device.home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    updated = await device_repo.update(
        device_id,
        name=update_data.name,
        manufacturer=update_data.manufacturer,
        model=update_data.model,
        power_rating_watts=update_data.power_rating_watts,
        room=update_data.room,
        metadata=update_data.metadata
    )
    
    return APIResponse(
        data=DeviceResponse.model_validate(updated),
        message="Device updated successfully"
    )


@router.delete("/{device_id}")
async def delete_device(
    device_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Remove a device.
    """
    device_repo = DeviceRepository(db)
    home_repo = HomeRepository(db)
    
    device = await device_repo.get_by_id(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Check access
    role = await home_repo.get_user_role(device.home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    await device_repo.delete(device_id)
    
    return APIResponse(message="Device removed successfully")


@router.post("/{device_id}/control", response_model=APIResponse[DeviceControlResponse])
async def control_device(
    device_id: UUID,
    control: DeviceControlRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_cache)
):
    """
    Control a device (turn ON/OFF, toggle).
    
    Sends command via MQTT to the device.
    """
    device_repo = DeviceRepository(db)
    home_repo = HomeRepository(db)
    
    device = await device_repo.get_by_id(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Check access
    role = await home_repo.get_user_role(device.home_id, current_user.id)
    if not role or role == "guest":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to control devices"
        )
    
    # Check if device is online
    if device.status == DeviceStatus.OFFLINE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Device is offline"
        )
    
    # Determine action
    action = control.action
    if action == DeviceAction.TOGGLE:
        action = DeviceAction.TURN_OFF if device.is_on else DeviceAction.TURN_ON
    
    # Send MQTT command
    import uuid
    message_id = str(uuid.uuid4())
    
    try:
        await mqtt_manager.send_device_command(
            device_id=str(device_id),
            mqtt_topic=device.mqtt_command_topic,
            action=action.value,
            message_id=message_id,
            source=control.source
        )
        
        # Update cached state optimistically
        await cache.set_device_state(
            str(device_id),
            {
                "is_on": action == DeviceAction.TURN_ON,
                "last_command": action.value,
                "last_command_at": datetime.utcnow().isoformat()
            }
        )
        
        return APIResponse(
            data=DeviceControlResponse(
                device_id=device_id,
                action=action,
                status="sent",
                message_id=message_id,
                timestamp=datetime.utcnow()
            )
        )
        
    except Exception as e:
        return APIResponse(
            data=DeviceControlResponse(
                device_id=device_id,
                action=action,
                status="failed",
                timestamp=datetime.utcnow()
            ),
            message=f"Failed to send command: {str(e)}"
        )


@router.get("/{device_id}/status", response_model=APIResponse[DeviceStatusResponse])
async def get_device_status(
    device_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_cache)
):
    """
    Get real-time device status.
    
    Returns cached status for low latency.
    """
    device_repo = DeviceRepository(db)
    home_repo = HomeRepository(db)
    
    device = await device_repo.get_by_id(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Check access
    role = await home_repo.get_user_role(device.home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Try to get cached state
    cached_state = await cache.get_device_state(str(device_id))
    
    # Get today's energy from repository
    from app.repositories.energy_repository import EnergyRepository
    energy_repo = EnergyRepository(db)
    
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    latest = await energy_repo.get_latest(device_id)
    
    return APIResponse(
        data=DeviceStatusResponse(
            device_id=device_id,
            is_on=cached_state.get("is_on", device.is_on) if cached_state else device.is_on,
            status=device.status,
            current_power_watts=latest.power_watts if latest else None,
            today_energy_kwh=None,  # TODO: Calculate from aggregates
            last_seen_at=device.last_seen_at,
            last_action=cached_state.get("last_command") if cached_state else None,
            last_action_at=cached_state.get("last_command_at") if cached_state else None
        )
    )
