"""
Device schemas.
"""
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID
from enum import Enum
from pydantic import BaseModel, Field


class DeviceType(str, Enum):
    """Types of smart devices supported."""
    PLUG = "plug"
    SWITCH = "switch"
    METER = "meter"
    THERMOSTAT = "thermostat"
    LIGHT = "light"
    SENSOR = "sensor"
    HVAC = "hvac"
    FAN = "fan"


class DeviceStatus(str, Enum):
    """Device connection status."""
    ONLINE = "online"
    OFFLINE = "offline"
    ERROR = "error"
    UPDATING = "updating"


class DeviceAction(str, Enum):
    """Device control actions."""
    TURN_ON = "turn_on"
    TURN_OFF = "turn_off"
    TOGGLE = "toggle"


# Device Schemas
class DeviceBase(BaseModel):
    """Base device schema."""
    name: str = Field(..., max_length=100)
    device_type: DeviceType
    manufacturer: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)
    mac_address: Optional[str] = Field(None, pattern="^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")
    power_rating_watts: Optional[int] = Field(None, ge=0, le=50000)
    room: Optional[str] = Field(None, max_length=50)


class DeviceCreate(DeviceBase):
    """Device creation request."""
    home_id: UUID
    metadata: Optional[Dict[str, Any]] = None


class DeviceUpdate(BaseModel):
    """Device update request."""
    name: Optional[str] = Field(None, max_length=100)
    manufacturer: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)
    power_rating_watts: Optional[int] = Field(None, ge=0, le=50000)
    room: Optional[str] = Field(None, max_length=50)
    metadata: Optional[Dict[str, Any]] = None


class DeviceResponse(BaseModel):
    """Device response."""
    id: UUID
    home_id: UUID
    device_type: DeviceType
    name: str
    manufacturer: Optional[str]
    model: Optional[str]
    firmware_version: Optional[str]
    mac_address: Optional[str]
    mqtt_topic: str
    status: DeviceStatus
    is_on: bool
    power_rating_watts: Optional[int]
    room: Optional[str]
    metadata: Dict[str, Any]
    last_seen_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DeviceRegistrationResponse(BaseModel):
    """Response after device registration with credentials."""
    device: DeviceResponse
    mqtt_credentials: Dict[str, str]


class DeviceControlRequest(BaseModel):
    """Device control request."""
    action: DeviceAction
    source: str = Field(default="user", pattern="^(user|automation|ai)$")
    scheduled_at: Optional[datetime] = None
    params: Optional[Dict[str, Any]] = None


class DeviceControlResponse(BaseModel):
    """Device control response."""
    device_id: UUID
    action: DeviceAction
    status: str = Field(..., description="sent, queued, failed")
    message_id: Optional[str] = None
    timestamp: datetime


class DeviceStatusResponse(BaseModel):
    """Real-time device status."""
    device_id: UUID
    is_on: bool
    status: DeviceStatus
    current_power_watts: Optional[float] = None
    today_energy_kwh: Optional[float] = None
    last_seen_at: Optional[datetime] = None
    last_action: Optional[str] = None
    last_action_at: Optional[datetime] = None


class DeviceTelemetry(BaseModel):
    """Device telemetry data from MQTT."""
    device_id: str
    power_watts: float = Field(..., ge=0)
    voltage: Optional[float] = Field(None, ge=0)
    current_amps: Optional[float] = Field(None, ge=0)
    energy_kwh: Optional[float] = Field(None, ge=0)
    power_factor: Optional[float] = Field(None, ge=0, le=1)
    is_on: bool
    timestamp: Optional[datetime] = None
