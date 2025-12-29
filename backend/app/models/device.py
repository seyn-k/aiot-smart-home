"""
Device-related database models.
Includes Device and DeviceCredential.
"""
import uuid
from datetime import datetime
from typing import Optional, List
from enum import Enum as PyEnum

from sqlalchemy import (
    String, Boolean, DateTime, ForeignKey, Text, Enum, Integer, JSON
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class DeviceType(str, PyEnum):
    """Types of smart devices supported."""
    PLUG = "plug"
    SWITCH = "switch"
    METER = "meter"
    THERMOSTAT = "thermostat"
    LIGHT = "light"
    SENSOR = "sensor"
    HVAC = "hvac"
    FAN = "fan"


class DeviceStatus(str, PyEnum):
    """Device connection status."""
    ONLINE = "online"
    OFFLINE = "offline"
    ERROR = "error"
    UPDATING = "updating"


class Device(Base):
    """IoT device model."""
    
    __tablename__ = "devices"
    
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
    device_type: Mapped[str] = mapped_column(
        Enum(DeviceType, name="device_type"),
        nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    manufacturer: Mapped[Optional[str]] = mapped_column(String(100))
    model: Mapped[Optional[str]] = mapped_column(String(100))
    firmware_version: Mapped[Optional[str]] = mapped_column(String(50))
    mac_address: Mapped[Optional[str]] = mapped_column(
        String(17), 
        unique=True,
        index=True
    )
    mqtt_topic: Mapped[str] = mapped_column(
        String(255), 
        unique=True, 
        nullable=False,
        index=True
    )
    status: Mapped[str] = mapped_column(
        Enum(DeviceStatus, name="device_status"),
        default=DeviceStatus.OFFLINE
    )
    is_on: Mapped[bool] = mapped_column(Boolean, default=False)
    power_rating_watts: Mapped[Optional[int]] = mapped_column(Integer)
    room: Mapped[Optional[str]] = mapped_column(String(50))
    device_metadata: Mapped[dict] = mapped_column(JSON, default=dict)
    last_seen_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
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
    home: Mapped["Home"] = relationship("Home", back_populates="devices")
    credentials: Mapped[Optional["DeviceCredential"]] = relationship(
        "DeviceCredential", 
        back_populates="device",
        uselist=False,
        cascade="all, delete-orphan"
    )
    energy_logs: Mapped[List["EnergyLog"]] = relationship(
        "EnergyLog", 
        back_populates="device",
        cascade="all, delete-orphan"
    )
    predictions: Mapped[List["AIPrediction"]] = relationship(
        "AIPrediction", 
        back_populates="device",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Device {self.name} ({self.device_type})>"
    
    @property
    def mqtt_command_topic(self) -> str:
        """Get the MQTT topic for sending commands to this device."""
        return f"{self.mqtt_topic}/command"
    
    @property
    def mqtt_status_topic(self) -> str:
        """Get the MQTT topic for receiving status from this device."""
        return f"{self.mqtt_topic}/status"
    
    @property
    def mqtt_telemetry_topic(self) -> str:
        """Get the MQTT topic for receiving telemetry from this device."""
        return f"{self.mqtt_topic}/telemetry"


class DeviceCredential(Base):
    """Device authentication credentials for MQTT connection."""
    
    __tablename__ = "device_credentials"
    
    device_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("devices.id", ondelete="CASCADE"),
        primary_key=True
    )
    client_id: Mapped[str] = mapped_column(
        String(255), 
        unique=True, 
        nullable=False
    )
    secret_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    certificate: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow
    )
    last_used_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    
    # Relationships
    device: Mapped["Device"] = relationship("Device", back_populates="credentials")
    
    def __repr__(self) -> str:
        return f"<DeviceCredential {self.client_id}>"


# Import for relationship references
from app.models.user import Home
from app.models.energy import EnergyLog
from app.models.ai_prediction import AIPrediction
