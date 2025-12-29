"""
Dashboard endpoints for the frontend summary view.
"""
from typing import Optional
from uuid import UUID
from datetime import datetime, timedelta
import httpx
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, get_cache
from app.core.redis import RedisCache
from app.config import settings
from app.repositories.user_repository import HomeRepository
from app.repositories.device_repository import DeviceRepository
from app.repositories.energy_repository import EnergyRepository
from app.repositories.automation_repository import AutomationRepository
from app.repositories.room_repository import RoomRepository
from app.repositories.activity_log_repository import ActivityLogRepository
from app.models.user import User
from app.models.activity_log import LogType, LogCategory
from app.schemas.dashboard import (
    DashboardSummaryResponse, WeatherResponse, QuickStatsResponse,
    HomeSettingsUpdate, StatCard, AIInsightDashboard, QuickActions
)
from app.schemas.common import APIResponse

router = APIRouter()


def get_greeting(hour: int) -> str:
    """Get time-appropriate greeting."""
    if 5 <= hour < 12:
        return "Good Morning"
    elif 12 <= hour < 17:
        return "Good Afternoon"
    elif 17 <= hour < 21:
        return "Good Evening"
    else:
        return "Good Night"


@router.get("/summary", response_model=APIResponse[DashboardSummaryResponse])
async def get_dashboard_summary(
    home_id: Optional[UUID] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_cache)
):
    """
    Get comprehensive dashboard summary.
    Matches the frontend dashboard requirements.
    """
    home_repo = HomeRepository(db)
    device_repo = DeviceRepository(db)
    energy_repo = EnergyRepository(db)
    auto_repo = AutomationRepository(db)
    
    # Get user's home
    homes = await home_repo.get_user_homes(current_user.id)
    if not homes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No homes found. Please create a home first."
        )
    
    # If home_id specified, use it; otherwise use first home
    if home_id:
        home = next((h for h in homes if h.id == home_id), None)
        if not home:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Home not found"
            )
    else:
        home = homes[0]
    
    # Get time-based greeting
    now = datetime.utcnow()
    # Adjust for home timezone if available
    hour = now.hour
    greeting = get_greeting(hour)
    
    # Get user's first name
    user_name = current_user.full_name.split()[0] if current_user.full_name else "User"
    
    # Get device stats
    devices = await device_repo.get_home_devices(home.id)
    online_devices = sum(1 for d in devices if d.status == "online")
    active_devices = sum(1 for d in devices if d.is_on)
    
    # Get today's energy
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    try:
        energy_data = await energy_repo.get_home_total_energy(home.id, today_start, now)
        today_energy = energy_data.get("total_energy_kwh", 0) or 0
    except Exception:
        today_energy = 0
    
    # Get weather (try cache first)
    weather_data = None
    try:
        cached_weather = await cache.get(f"weather:{home.id}")
        if cached_weather:
            weather_data = cached_weather
        elif home.latitude and home.longitude:
            # Fetch from OpenWeatherMap (if API key is configured)
            weather_data = await fetch_weather(home.latitude, home.longitude, cache, str(home.id))
    except Exception:
        pass
    
    # Get home settings
    home_settings = home.settings or {}
    security_armed = home_settings.get("security_armed", False)
    eco_mode = home_settings.get("eco_mode", False)
    night_mode = home_settings.get("night_mode", False)
    
    # Build stat cards
    stats = [
        StatCard(
            id="weather",
            title="Weather",
            value=f"{weather_data.get('temperature', 24)}°C" if weather_data else "24°C",
            sub=weather_data.get("condition", "Clear") if weather_data else "Clear",
            icon="cloud-rain" if (weather_data and "rain" in weather_data.get("condition", "").lower()) else "sun",
            color="#38bdf8"
        ),
        StatCard(
            id="energy",
            title="Energy",
            value=f"{today_energy:.1f} kWh",
            sub="Daily Usage",
            icon="zap",
            color="#fbbf24"
        ),
        StatCard(
            id="security",
            title="Security",
            value="Armed" if security_armed else "Disarmed",
            sub="All Systems",
            icon="shield",
            color="#34d399" if security_armed else "#f87171"
        ),
        StatCard(
            id="internet",
            title="Internet",
            value="350 Mbps",  # This would come from network monitoring
            sub="Online",
            icon="wifi",
            color="#8b5cf6"
        )
    ]
    
    # Generate AI insight
    ai_insight = None
    if today_energy > 15:  # Example threshold
        ai_insight = AIInsightDashboard(
            id=f"insight_{now.timestamp()}",
            message="Unusual energy consumption detected in the Kitchen during late hours.",
            recommendation="Enable Eco Mode to optimize appliance usage when not in use.",
            type="energy",
            actionable=True
        )
    elif active_devices > len(devices) * 0.7:
        ai_insight = AIInsightDashboard(
            id=f"insight_{now.timestamp()}",
            message=f"You have {active_devices} devices currently active.",
            recommendation="Consider turning off unused devices to save energy.",
            type="info",
            actionable=True
        )
    
    # Build response
    return APIResponse(
        data=DashboardSummaryResponse(
            user={"name": user_name, "greeting": greeting},
            summary=f"Here's what's happening in your home today.",
            stats=stats,
            aiInsight=ai_insight,
            quickActions=QuickActions(
                securityArmed=security_armed,
                nightMode=night_mode,
                ecoMode=eco_mode
            )
        )
    )


async def fetch_weather(lat: float, lon: float, cache: RedisCache, home_id: str) -> Optional[dict]:
    """Fetch weather data from OpenWeatherMap API."""
    api_key = getattr(settings, 'openweather_api_key', None)
    if not api_key:
        return None
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.openweathermap.org/data/2.5/weather",
                params={
                    "lat": lat,
                    "lon": lon,
                    "appid": api_key,
                    "units": "metric"
                },
                timeout=5.0
            )
            
            if response.status_code == 200:
                data = response.json()
                weather = {
                    "temperature": round(data["main"]["temp"]),
                    "condition": data["weather"][0]["main"],
                    "condition_icon": data["weather"][0]["icon"],
                    "humidity": data["main"]["humidity"],
                    "wind_speed": data["wind"]["speed"],
                    "location": data.get("name", "Unknown")
                }
                
                # Cache for 30 minutes
                await cache.set(f"weather:{home_id}", weather, expire=1800)
                
                return weather
    except Exception:
        pass
    
    return None


@router.get("/weather", response_model=APIResponse[WeatherResponse])
async def get_weather(
    home_id: UUID = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_cache)
):
    """Get weather data for a home's location."""
    home_repo = HomeRepository(db)
    
    # Check access
    role = await home_repo.get_user_role(home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home not found"
        )
    
    home = await home_repo.get_home_with_devices(home_id)
    if not home:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home not found"
        )
    
    # Try to get weather
    if home.latitude and home.longitude:
        weather = await fetch_weather(home.latitude, home.longitude, cache, str(home_id))
        if weather:
            return APIResponse(
                data=WeatherResponse(
                    temperature=weather["temperature"],
                    temperature_unit="celsius",
                    condition=weather["condition"],
                    condition_icon=weather.get("condition_icon", ""),
                    humidity=weather["humidity"],
                    wind_speed=weather["wind_speed"],
                    wind_unit="km/h",
                    location=weather["location"],
                    updated_at=datetime.utcnow()
                )
            )
    
    # Return default weather if no location or API fails
    return APIResponse(
        data=WeatherResponse(
            temperature=24.0,
            temperature_unit="celsius",
            condition="Clear",
            condition_icon="01d",
            humidity=65,
            wind_speed=10.0,
            wind_unit="km/h",
            location=home.address or "Home",
            updated_at=datetime.utcnow()
        )
    )


@router.get("/quick-stats", response_model=APIResponse[QuickStatsResponse])
async def get_quick_stats(
    home_id: UUID = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get quick statistics for a home."""
    home_repo = HomeRepository(db)
    device_repo = DeviceRepository(db)
    energy_repo = EnergyRepository(db)
    auto_repo = AutomationRepository(db)
    room_repo = RoomRepository(db)
    
    # Check access
    role = await home_repo.get_user_role(home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home not found"
        )
    
    # Get devices
    devices = await device_repo.get_home_devices(home_id)
    online = sum(1 for d in devices if d.status == "online")
    offline = len(devices) - online
    
    # Get rooms
    rooms = await room_repo.get_home_rooms(home_id)
    
    # Get active automations
    automations = await auto_repo.get_home_rules(home_id, enabled_only=True)
    
    # Get today's energy
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    try:
        energy_data = await energy_repo.get_home_total_energy(home_id, today_start, now)
        today_energy = energy_data.get("total_energy_kwh", 0) or 0
    except Exception:
        today_energy = 0
    
    # Get home settings
    home = await home_repo.get_home_with_devices(home_id)
    settings = home.settings or {}
    security_status = "Armed" if settings.get("security_armed", False) else "Disarmed"
    
    return APIResponse(
        data=QuickStatsResponse(
            total_devices=len(devices),
            online_devices=online,
            offline_devices=offline,
            active_automations=len(automations),
            total_rooms=len(rooms),
            energy_today_kwh=round(today_energy, 2),
            security_status=security_status
        )
    )


@router.put("/settings", response_model=APIResponse[dict])
async def update_home_settings(
    home_id: UUID = Query(...),
    settings_update: HomeSettingsUpdate = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update home settings (eco mode, night mode, security)."""
    home_repo = HomeRepository(db)
    log_repo = ActivityLogRepository(db)
    
    # Check access
    role = await home_repo.get_user_role(home_id, current_user.id)
    if not role or role == "guest":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    home = await home_repo.get_home_with_devices(home_id)
    if not home:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home not found"
        )
    
    # Update settings
    current_settings = home.settings or {}
    update_data = settings_update.model_dump(exclude_none=True, by_alias=False)
    
    changes = []
    for key, value in update_data.items():
        if current_settings.get(key) != value:
            changes.append(f"{key.replace('_', ' ').title()}: {'On' if value else 'Off'}")
            current_settings[key] = value
    
    await home_repo.update(home_id, settings=current_settings)
    
    # Log the change
    if changes:
        await log_repo.create(
            home_id=home_id,
            message=f"Home settings updated: {', '.join(changes)}",
            log_type=LogType.INFO,
            category=LogCategory.SYSTEM,
            details={"changes": update_data},
            user_id=current_user.id
        )
    
    return APIResponse(
        data=current_settings,
        message="Settings updated successfully"
    )


@router.post("/arm-security")
async def toggle_security(
    home_id: UUID = Query(...),
    armed: bool = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Toggle security arm/disarm."""
    home_repo = HomeRepository(db)
    log_repo = ActivityLogRepository(db)
    
    # Check access
    role = await home_repo.get_user_role(home_id, current_user.id)
    if not role or role == "guest":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    home = await home_repo.get_home_with_devices(home_id)
    if not home:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home not found"
        )
    
    current_settings = home.settings or {}
    current_settings["security_armed"] = armed
    
    await home_repo.update(home_id, settings=current_settings)
    
    # Log the change
    await log_repo.create(
        home_id=home_id,
        message=f"Security {'armed' if armed else 'disarmed'} by {current_user.full_name or current_user.email}",
        log_type=LogType.SUCCESS if armed else LogType.WARNING,
        category=LogCategory.SECURITY,
        details={"armed": armed},
        user_id=current_user.id
    )
    
    return APIResponse(
        data={"security_armed": armed},
        message=f"Security {'armed' if armed else 'disarmed'} successfully"
    )
