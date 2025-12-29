"""
Dashboard schemas.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class StatCard(BaseModel):
    """Dashboard stat card."""
    id: str
    title: str
    value: str
    sub: str
    icon: str
    color: str


class AIInsightDashboard(BaseModel):
    """AI insight for dashboard."""
    id: str
    message: str
    recommendation: Optional[str] = None
    type: str = Field(default="info", pattern="^(energy|security|automation|info|warning)$")
    actionable: bool = False


class QuickActions(BaseModel):
    """Quick action states."""
    security_armed: bool = Field(alias="securityArmed")
    night_mode: bool = Field(alias="nightMode")
    eco_mode: bool = Field(alias="ecoMode")
    
    class Config:
        populate_by_name = True


class DashboardSummaryResponse(BaseModel):
    """Dashboard summary response - matches frontend expectations."""
    user: Dict[str, str]
    summary: str
    stats: List[StatCard]
    ai_insight: Optional[AIInsightDashboard] = Field(alias="aiInsight")
    quick_actions: QuickActions = Field(alias="quickActions")
    
    class Config:
        populate_by_name = True


class WeatherResponse(BaseModel):
    """Weather data response."""
    temperature: float
    temperature_unit: str = "celsius"
    condition: str
    condition_icon: str
    humidity: int
    wind_speed: float
    wind_unit: str = "km/h"
    location: str
    forecast: Optional[List[Dict[str, Any]]] = None
    updated_at: datetime


class QuickStatsResponse(BaseModel):
    """Quick stats response."""
    total_devices: int
    online_devices: int
    offline_devices: int
    active_automations: int
    total_rooms: int
    energy_today_kwh: float
    security_status: str


class HomeSettingsUpdate(BaseModel):
    """Home settings update request."""
    eco_mode: Optional[bool] = Field(None, alias="ecoMode")
    night_mode: Optional[bool] = Field(None, alias="nightMode")
    security_armed: Optional[bool] = Field(None, alias="securityArmed")
    vacation_mode: Optional[bool] = Field(None, alias="vacationMode")
    
    class Config:
        populate_by_name = True
