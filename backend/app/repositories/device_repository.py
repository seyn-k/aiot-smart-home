"""
Device repository for database operations.
"""
import secrets
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.device import Device, DeviceCredential, DeviceType, DeviceStatus
from app.core.security import hash_password


class DeviceRepository:
    """Repository for Device-related database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(
        self,
        home_id: str | UUID,
        device_type: DeviceType,
        name: str,
        manufacturer: Optional[str] = None,
        model: Optional[str] = None,
        mac_address: Optional[str] = None,
        power_rating_watts: Optional[int] = None,
        room: Optional[str] = None,
        metadata: Optional[dict] = None
    ) -> tuple[Device, str]:
        """
        Create a new device with credentials.
        
        Returns:
            Tuple of (Device, plain_secret) - secret is only returned once
        """
        # Generate MQTT topic
        device_id = str(UUID(int=secrets.randbits(128)))
        mqtt_topic = f"home/{home_id}/devices/{device_id}"
        
        device = Device(
            id=device_id,
            home_id=home_id,
            device_type=device_type,
            name=name,
            manufacturer=manufacturer,
            model=model,
            mac_address=mac_address,
            mqtt_topic=mqtt_topic,
            power_rating_watts=power_rating_watts,
            room=room,
            metadata=metadata or {}
        )
        self.db.add(device)
        await self.db.flush()
        
        # Generate device credentials
        client_id = f"device-{device_id[:8]}"
        plain_secret = secrets.token_urlsafe(32)
        
        credential = DeviceCredential(
            device_id=device.id,
            client_id=client_id,
            secret_hash=hash_password(plain_secret)
        )
        self.db.add(credential)
        await self.db.flush()
        
        return device, plain_secret
    
    async def get_by_id(self, device_id: str | UUID) -> Optional[Device]:
        """Get device by ID."""
        result = await self.db.execute(
            select(Device).where(Device.id == device_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_mqtt_topic(self, mqtt_topic: str) -> Optional[Device]:
        """Get device by MQTT topic."""
        result = await self.db.execute(
            select(Device).where(Device.mqtt_topic == mqtt_topic)
        )
        return result.scalar_one_or_none()
    
    async def get_by_mac_address(self, mac_address: str) -> Optional[Device]:
        """Get device by MAC address."""
        result = await self.db.execute(
            select(Device).where(Device.mac_address == mac_address)
        )
        return result.scalar_one_or_none()
    
    async def get_home_devices(
        self, 
        home_id: str | UUID,
        device_type: Optional[DeviceType] = None,
        status: Optional[DeviceStatus] = None
    ) -> List[Device]:
        """Get all devices for a home with optional filters."""
        query = select(Device).where(Device.home_id == home_id)
        
        if device_type:
            query = query.where(Device.device_type == device_type)
        if status:
            query = query.where(Device.status == status)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def update(
        self, 
        device_id: str | UUID, 
        **kwargs
    ) -> Optional[Device]:
        """Update device attributes."""
        update_data = {k: v for k, v in kwargs.items() if v is not None}
        
        if not update_data:
            return await self.get_by_id(device_id)
        
        await self.db.execute(
            update(Device).where(Device.id == device_id).values(**update_data)
        )
        await self.db.flush()
        return await self.get_by_id(device_id)
    
    async def update_status(
        self,
        device_id: str | UUID,
        status: DeviceStatus,
        is_on: Optional[bool] = None
    ) -> bool:
        """Update device status and optionally on/off state."""
        update_values = {
            "status": status,
            "last_seen_at": datetime.utcnow()
        }
        if is_on is not None:
            update_values["is_on"] = is_on
        
        result = await self.db.execute(
            update(Device).where(Device.id == device_id).values(**update_values)
        )
        await self.db.flush()
        return result.rowcount > 0
    
    async def delete(self, device_id: str | UUID) -> bool:
        """Delete a device."""
        result = await self.db.execute(
            delete(Device).where(Device.id == device_id)
        )
        return result.rowcount > 0
    
    async def get_credential(
        self, 
        client_id: str
    ) -> Optional[DeviceCredential]:
        """Get device credential by client ID."""
        result = await self.db.execute(
            select(DeviceCredential)
            .where(DeviceCredential.client_id == client_id)
            .options(selectinload(DeviceCredential.device))
        )
        return result.scalar_one_or_none()
    
    async def update_last_seen(self, device_id: str | UUID):
        """Update device last seen timestamp."""
        await self.db.execute(
            update(Device)
            .where(Device.id == device_id)
            .values(
                last_seen_at=datetime.utcnow(),
                status=DeviceStatus.ONLINE
            )
        )
        await self.db.flush()
    
    async def get_online_devices_count(self, home_id: str | UUID) -> int:
        """Count online devices in a home."""
        from sqlalchemy import func
        result = await self.db.execute(
            select(func.count(Device.id))
            .where(
                Device.home_id == home_id,
                Device.status == DeviceStatus.ONLINE
            )
        )
        return result.scalar() or 0
