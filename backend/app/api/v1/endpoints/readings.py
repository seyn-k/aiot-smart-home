"""
API endpoints for querying home readings data.
"""
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.home_reading import HomeReading
from pydantic import BaseModel


router = APIRouter(prefix="/readings", tags=["Home Readings"])


class ReadingStats(BaseModel):
    """Statistics for home readings."""
    total_readings: int
    date_range_start: Optional[datetime]
    date_range_end: Optional[datetime]
    avg_usage_kw: float
    max_usage_kw: float
    avg_solar_kw: float
    avg_temperature: Optional[float]


class DevicePowerSummary(BaseModel):
    """Power summary for a device."""
    device_name: str
    total_kwh: float
    avg_kw: float
    max_kw: float
    percentage_of_total: float


class HourlyUsage(BaseModel):
    """Hourly usage data."""
    hour: int
    avg_usage_kw: float
    avg_solar_kw: float
    avg_temperature: Optional[float]


class DailyUsage(BaseModel):
    """Daily usage data."""
    date: str
    total_usage_kwh: float
    total_solar_kwh: float
    avg_temperature: Optional[float]
    readings_count: int


@router.get("/stats", response_model=ReadingStats)
async def get_reading_stats(
    db: AsyncSession = Depends(get_db)
):
    """Get overall statistics for home readings."""
    result = await db.execute(text("""
        SELECT 
            COUNT(*) as total_readings,
            MIN(time) as date_range_start,
            MAX(time) as date_range_end,
            COALESCE(AVG(use_kw), 0) as avg_usage_kw,
            COALESCE(MAX(use_kw), 0) as max_usage_kw,
            COALESCE(AVG(solar_kw), 0) as avg_solar_kw,
            AVG(temperature) as avg_temperature
        FROM home_readings
    """))
    row = result.fetchone()
    
    if not row or row[0] == 0:
        raise HTTPException(status_code=404, detail="No readings found. Please import dataset first.")
    
    return ReadingStats(
        total_readings=row[0],
        date_range_start=row[1],
        date_range_end=row[2],
        avg_usage_kw=round(row[3], 4),
        max_usage_kw=round(row[4], 4),
        avg_solar_kw=round(row[5], 4),
        avg_temperature=round(row[6], 2) if row[6] else None
    )


@router.get("/hourly-pattern")
async def get_hourly_pattern(
    db: AsyncSession = Depends(get_db),
    days: int = Query(default=30, ge=1, le=365, description="Number of days to analyze")
):
    """Get average usage pattern by hour of day."""
    result = await db.execute(text(f"""
        SELECT 
            EXTRACT(HOUR FROM time) as hour,
            AVG(use_kw) as avg_usage,
            AVG(solar_kw) as avg_solar,
            AVG(temperature) as avg_temp
        FROM home_readings
        WHERE time > NOW() - INTERVAL '{days} days'
        GROUP BY EXTRACT(HOUR FROM time)
        ORDER BY hour
    """))
    rows = result.fetchall()
    
    # If no recent data, get all-time pattern
    if not rows:
        result = await db.execute(text("""
            SELECT 
                EXTRACT(HOUR FROM time) as hour,
                AVG(use_kw) as avg_usage,
                AVG(solar_kw) as avg_solar,
                AVG(temperature) as avg_temp
            FROM home_readings
            GROUP BY EXTRACT(HOUR FROM time)
            ORDER BY hour
        """))
        rows = result.fetchall()
    
    return [
        HourlyUsage(
            hour=int(row[0]),
            avg_usage_kw=round(row[1], 4),
            avg_solar_kw=round(row[2], 4),
            avg_temperature=round(row[3], 2) if row[3] else None
        )
        for row in rows
    ]


@router.get("/daily-usage")
async def get_daily_usage(
    db: AsyncSession = Depends(get_db),
    days: int = Query(default=30, ge=1, le=365, description="Number of days to retrieve")
):
    """Get daily usage totals."""
    result = await db.execute(text(f"""
        SELECT 
            DATE(time) as date,
            SUM(use_kw) / 60 as total_usage_kwh,
            SUM(solar_kw) / 60 as total_solar_kwh,
            AVG(temperature) as avg_temp,
            COUNT(*) as readings_count
        FROM home_readings
        GROUP BY DATE(time)
        ORDER BY date DESC
        LIMIT {days}
    """))
    rows = result.fetchall()
    
    return [
        DailyUsage(
            date=str(row[0]),
            total_usage_kwh=round(row[1], 2),
            total_solar_kwh=round(row[2], 2),
            avg_temperature=round(row[3], 1) if row[3] else None,
            readings_count=row[4]
        )
        for row in rows
    ]


@router.get("/device-breakdown")
async def get_device_breakdown(
    db: AsyncSession = Depends(get_db)
):
    """Get power consumption breakdown by device."""
    result = await db.execute(text("""
        SELECT 
            AVG(use_kw) as total_avg,
            AVG(dishwasher_kw) as dishwasher,
            AVG(furnace_1_kw) as furnace_1,
            AVG(furnace_2_kw) as furnace_2,
            AVG(home_office_kw) as home_office,
            AVG(fridge_kw) as fridge,
            AVG(wine_cellar_kw) as wine_cellar,
            AVG(garage_door_kw) as garage_door,
            AVG(kitchen_12_kw) as kitchen_12,
            AVG(kitchen_14_kw) as kitchen_14,
            AVG(kitchen_38_kw) as kitchen_38,
            AVG(barn_kw) as barn,
            AVG(well_kw) as well,
            AVG(microwave_kw) as microwave,
            AVG(living_room_kw) as living_room
        FROM home_readings
    """))
    row = result.fetchone()
    
    if not row:
        return []
    
    total_avg = row[0] or 1  # Avoid division by zero
    
    devices = [
        ("Dishwasher", row[1]),
        ("Furnace 1", row[2]),
        ("Furnace 2", row[3]),
        ("Home Office", row[4]),
        ("Fridge", row[5]),
        ("Wine Cellar", row[6]),
        ("Garage Door", row[7]),
        ("Kitchen 12", row[8]),
        ("Kitchen 14", row[9]),
        ("Kitchen 38", row[10]),
        ("Barn", row[11]),
        ("Well", row[12]),
        ("Microwave", row[13]),
        ("Living Room", row[14]),
    ]
    
    return [
        DevicePowerSummary(
            device_name=name,
            total_kwh=0,  # Would need sum for total
            avg_kw=round(avg or 0, 4),
            max_kw=0,  # Would need max query
            percentage_of_total=round(((avg or 0) / total_avg) * 100, 2)
        )
        for name, avg in devices
        if avg and avg > 0.0001  # Filter out near-zero devices
    ]


@router.get("/weather-correlation")
async def get_weather_correlation(
    db: AsyncSession = Depends(get_db)
):
    """Analyze correlation between weather and energy usage."""
    result = await db.execute(text("""
        SELECT 
            CASE 
                WHEN temperature < 40 THEN 'Cold (<40°F)'
                WHEN temperature < 60 THEN 'Cool (40-60°F)'
                WHEN temperature < 80 THEN 'Warm (60-80°F)'
                ELSE 'Hot (>80°F)'
            END as temp_range,
            AVG(use_kw) as avg_usage,
            AVG(furnace_1_kw + furnace_2_kw) as avg_heating,
            COUNT(*) as readings_count
        FROM home_readings
        WHERE temperature IS NOT NULL
        GROUP BY 
            CASE 
                WHEN temperature < 40 THEN 'Cold (<40°F)'
                WHEN temperature < 60 THEN 'Cool (40-60°F)'
                WHEN temperature < 80 THEN 'Warm (60-80°F)'
                ELSE 'Hot (>80°F)'
            END
        ORDER BY avg_usage DESC
    """))
    rows = result.fetchall()
    
    return [
        {
            "temperature_range": row[0],
            "avg_usage_kw": round(row[1], 4),
            "avg_heating_kw": round(row[2], 4),
            "readings_count": row[3]
        }
        for row in rows
    ]


@router.get("/solar-performance")
async def get_solar_performance(
    db: AsyncSession = Depends(get_db)
):
    """Analyze solar panel performance."""
    result = await db.execute(text("""
        SELECT 
            EXTRACT(HOUR FROM time) as hour,
            AVG(solar_kw) as avg_solar,
            MAX(solar_kw) as max_solar,
            AVG(cloud_cover) as avg_cloud_cover
        FROM home_readings
        WHERE solar_kw > 0
        GROUP BY EXTRACT(HOUR FROM time)
        ORDER BY hour
    """))
    rows = result.fetchall()
    
    return [
        {
            "hour": int(row[0]),
            "avg_solar_kw": round(row[1], 4),
            "max_solar_kw": round(row[2], 4),
            "avg_cloud_cover": round(row[3], 2) if row[3] else None
        }
        for row in rows
    ]
