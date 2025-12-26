"""
Energy monitoring endpoints.
"""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.repositories.user_repository import HomeRepository
from app.repositories.device_repository import DeviceRepository
from app.repositories.energy_repository import EnergyRepository
from app.models.user import User
from app.schemas.energy import (
    EnergyLogResponse, EnergyHistoryResponse, EnergySummaryResponse,
    RealTimeEnergyResponse, EnergyDataPoint, TimeInterval
)
from app.schemas.common import APIResponse

router = APIRouter()


@router.get("/realtime", response_model=APIResponse[RealTimeEnergyResponse])
async def get_realtime_energy(
    home_id: Optional[UUID] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get real-time energy usage across all devices.
    """
    home_repo = HomeRepository(db)
    device_repo = DeviceRepository(db)
    energy_repo = EnergyRepository(db)
    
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
    
    # Get all devices and their latest readings
    devices_data = []
    total_power = 0
    devices_on = 0
    devices_total = 0
    
    for hid in home_ids:
        devices = await device_repo.get_home_devices(hid)
        for device in devices:
            devices_total += 1
            latest = await energy_repo.get_latest(device.id)
            
            power = latest.power_watts if latest else 0
            is_on = device.is_on
            
            if is_on:
                devices_on += 1
                total_power += power
            
            devices_data.append({
                "device_id": str(device.id),
                "name": device.name,
                "room": device.room,
                "power_watts": power,
                "is_on": is_on
            })
    
    return APIResponse(
        data=RealTimeEnergyResponse(
            timestamp=datetime.utcnow(),
            total_power_watts=total_power,
            devices_on=devices_on,
            devices_total=devices_total,
            devices=devices_data
        )
    )


@router.get("/history", response_model=APIResponse[EnergyHistoryResponse])
async def get_energy_history(
    device_id: Optional[UUID] = Query(None),
    home_id: Optional[UUID] = Query(None),
    start: datetime = Query(...),
    end: datetime = Query(...),
    interval: TimeInterval = Query(TimeInterval.HOUR),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get historical energy data with aggregation.
    """
    home_repo = HomeRepository(db)
    device_repo = DeviceRepository(db)
    energy_repo = EnergyRepository(db)
    
    # Validate time range
    if end <= start:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End time must be after start time"
        )
    
    max_range = timedelta(days=365)
    if end - start > max_range:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Time range cannot exceed 1 year"
        )
    
    # Check access
    if device_id:
        device = await device_repo.get_by_id(device_id)
        if not device:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Device not found"
            )
        role = await home_repo.get_user_role(device.home_id, current_user.id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Device not found"
            )
    
    # Get aggregated data based on interval
    if interval == TimeInterval.HOUR:
        data = await energy_repo.get_hourly_summary(device_id, start, end)
    else:
        data = await energy_repo.get_daily_summary(device_id, start, end)
    
    # Calculate totals
    total_energy = sum(d.get("total_energy", 0) or 0 for d in data)
    
    # Convert to response format
    data_points = [
        EnergyDataPoint(
            timestamp=d.get("hour") or d.get("day"),
            avg_power_watts=d.get("avg_power", 0) or 0,
            max_power_watts=d.get("max_power"),
            min_power_watts=d.get("min_power"),
            total_energy_kwh=d.get("total_energy", 0) or 0,
            sample_count=d.get("sample_count", 0)
        )
        for d in data
    ]
    
    # Estimate cost (simple calculation)
    rate_per_kwh = 0.15  # Default rate
    estimated_cost = total_energy * rate_per_kwh
    
    return APIResponse(
        data=EnergyHistoryResponse(
            device_id=device_id,
            period={"start": start.isoformat(), "end": end.isoformat()},
            interval=interval,
            total_energy_kwh=total_energy,
            estimated_cost=estimated_cost,
            data_points=data_points
        )
    )


@router.get("/summary", response_model=APIResponse[EnergySummaryResponse])
async def get_energy_summary(
    period: str = Query("today", pattern="^(today|week|month)$"),
    home_id: Optional[UUID] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get energy consumption summary for a period.
    """
    home_repo = HomeRepository(db)
    device_repo = DeviceRepository(db)
    energy_repo = EnergyRepository(db)
    
    # Determine time range
    now = datetime.utcnow()
    if period == "today":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif period == "week":
        start = now - timedelta(days=7)
    else:  # month
        start = now - timedelta(days=30)
    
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
    
    # Aggregate across homes
    total_energy = 0
    total_avg_power = 0
    peak_power = 0
    top_consumers = []
    
    for hid in home_ids:
        summary = await energy_repo.get_home_total_energy(hid, start, now)
        total_energy += summary.get("total_energy_kwh", 0)
        total_avg_power += summary.get("avg_power_watts", 0)
        peak_power = max(peak_power, summary.get("peak_power_watts", 0))
        
        # Get per-device breakdown
        devices = await device_repo.get_home_devices(hid)
        for device in devices:
            device_data = await energy_repo.get_home_total_energy(
                hid, start, now
            )
            top_consumers.append({
                "device_id": str(device.id),
                "name": device.name,
                "room": device.room,
                "energy_kwh": device_data.get("total_energy_kwh", 0)
            })
    
    # Sort top consumers
    top_consumers.sort(key=lambda x: x.get("energy_kwh", 0), reverse=True)
    top_consumers = top_consumers[:5]  # Top 5
    
    # Estimate cost
    rate_per_kwh = 0.15
    estimated_cost = total_energy * rate_per_kwh
    
    return APIResponse(
        data=EnergySummaryResponse(
            period=period,
            total_energy_kwh=total_energy,
            avg_power_watts=total_avg_power,
            peak_power_watts=peak_power,
            estimated_cost_usd=estimated_cost,
            comparison_previous_period=None,  # TODO: Implement comparison
            top_consumers=top_consumers
        )
    )


@router.get("/device/{device_id}", response_model=APIResponse[List[EnergyLogResponse]])
async def get_device_energy_logs(
    device_id: UUID,
    start: datetime = Query(...),
    end: datetime = Query(...),
    limit: int = Query(1000, le=10000),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get raw energy logs for a specific device.
    """
    home_repo = HomeRepository(db)
    device_repo = DeviceRepository(db)
    energy_repo = EnergyRepository(db)
    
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
    
    logs = await energy_repo.get_device_logs(device_id, start, end, limit)
    
    return APIResponse(
        data=[EnergyLogResponse.model_validate(log) for log in logs]
    )
