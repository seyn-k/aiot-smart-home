"""
Energy monitoring schemas.
"""
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from enum import Enum
from pydantic import BaseModel, Field


class TimeInterval(str, Enum):
    """Time intervals for aggregation."""
    MINUTE = "minute"
    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"


# Energy Log Schemas
class EnergyLogCreate(BaseModel):
    """Energy log creation (internal use)."""
    device_id: UUID
    power_watts: float = Field(..., ge=0)
    voltage: Optional[float] = Field(None, ge=0)
    current_amps: Optional[float] = Field(None, ge=0)
    energy_kwh: Optional[float] = Field(None, ge=0)
    power_factor: Optional[float] = Field(None, ge=0, le=1)
    is_on: bool
    timestamp: Optional[datetime] = None


class EnergyLogResponse(BaseModel):
    """Single energy log entry."""
    time: datetime
    device_id: UUID
    power_watts: float
    voltage: Optional[float]
    current_amps: Optional[float]
    energy_kwh: Optional[float]
    is_on: bool
    
    class Config:
        from_attributes = True


class EnergyDataPoint(BaseModel):
    """Aggregated energy data point."""
    timestamp: datetime
    avg_power_watts: float
    max_power_watts: Optional[float] = None
    min_power_watts: Optional[float] = None
    total_energy_kwh: float
    sample_count: int


class EnergyHistoryRequest(BaseModel):
    """Request parameters for energy history."""
    device_id: Optional[UUID] = None
    start_time: datetime
    end_time: datetime
    interval: TimeInterval = TimeInterval.HOUR


class EnergyHistoryResponse(BaseModel):
    """Energy history response."""
    device_id: Optional[UUID]
    period: dict  # {"start": datetime, "end": datetime}
    interval: TimeInterval
    total_energy_kwh: float
    estimated_cost: Optional[float] = None
    data_points: List[EnergyDataPoint]


class EnergySummaryResponse(BaseModel):
    """Energy summary for a period."""
    period: str  # "today", "week", "month", etc.
    total_energy_kwh: float
    avg_power_watts: float
    peak_power_watts: float
    estimated_cost_usd: Optional[float] = None
    comparison_previous_period: Optional[float] = None  # percentage change
    top_consumers: Optional[List[dict]] = None


class RealTimeEnergyResponse(BaseModel):
    """Real-time energy across all devices."""
    timestamp: datetime
    total_power_watts: float
    devices_on: int
    devices_total: int
    devices: List[dict]  # [{device_id, name, power_watts, is_on}]


class EnergyCostSettings(BaseModel):
    """Energy cost calculation settings."""
    rate_per_kwh: float = Field(..., ge=0, description="Cost per kWh")
    currency: str = Field(default="USD", max_length=3)
    peak_rate: Optional[float] = Field(None, ge=0)
    peak_hours_start: Optional[int] = Field(None, ge=0, le=23)
    peak_hours_end: Optional[int] = Field(None, ge=0, le=23)
