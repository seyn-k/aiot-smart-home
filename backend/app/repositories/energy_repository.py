"""
Energy repository for database operations.
Optimized for time-series queries.
"""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.energy import EnergyLog


class EnergyRepository:
    """Repository for energy log database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(
        self,
        device_id: str | UUID,
        power_watts: float,
        is_on: bool,
        voltage: Optional[float] = None,
        current_amps: Optional[float] = None,
        energy_kwh: Optional[float] = None,
        power_factor: Optional[float] = None,
        timestamp: Optional[datetime] = None
    ) -> EnergyLog:
        """Create a new energy log entry."""
        log = EnergyLog(
            time=timestamp or datetime.utcnow(),
            device_id=device_id,
            power_watts=power_watts,
            voltage=voltage,
            current_amps=current_amps,
            energy_kwh=energy_kwh,
            power_factor=power_factor,
            is_on=is_on
        )
        self.db.add(log)
        await self.db.flush()
        return log
    
    async def bulk_create(self, logs: List[dict]) -> int:
        """Bulk insert energy logs for performance."""
        if not logs:
            return 0
        
        entries = [
            EnergyLog(
                time=log.get("time", datetime.utcnow()),
                device_id=log["device_id"],
                power_watts=log["power_watts"],
                voltage=log.get("voltage"),
                current_amps=log.get("current_amps"),
                energy_kwh=log.get("energy_kwh"),
                power_factor=log.get("power_factor"),
                is_on=log["is_on"]
            )
            for log in logs
        ]
        
        self.db.add_all(entries)
        await self.db.flush()
        return len(entries)
    
    async def get_device_logs(
        self,
        device_id: str | UUID,
        start_time: datetime,
        end_time: datetime,
        limit: int = 1000
    ) -> List[EnergyLog]:
        """Get energy logs for a device in a time range."""
        result = await self.db.execute(
            select(EnergyLog)
            .where(
                EnergyLog.device_id == device_id,
                EnergyLog.time >= start_time,
                EnergyLog.time <= end_time
            )
            .order_by(EnergyLog.time.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_latest(
        self, 
        device_id: str | UUID
    ) -> Optional[EnergyLog]:
        """Get the most recent energy log for a device."""
        result = await self.db.execute(
            select(EnergyLog)
            .where(EnergyLog.device_id == device_id)
            .order_by(EnergyLog.time.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()
    
    async def get_hourly_summary(
        self,
        device_id: str | UUID,
        start_time: datetime,
        end_time: datetime
    ) -> List[dict]:
        """
        Get hourly aggregated energy data.
        Uses TimescaleDB time_bucket if available, falls back to standard SQL.
        """
        # Using standard SQL date_trunc for PostgreSQL compatibility
        query = text("""
            SELECT 
                date_trunc('hour', time) as hour,
                AVG(power_watts) as avg_power,
                MAX(power_watts) as max_power,
                MIN(power_watts) as min_power,
                SUM(energy_kwh) as total_energy,
                COUNT(*) as sample_count
            FROM energy_logs
            WHERE device_id = :device_id
              AND time >= :start_time
              AND time <= :end_time
            GROUP BY date_trunc('hour', time)
            ORDER BY hour
        """)
        
        result = await self.db.execute(
            query,
            {
                "device_id": str(device_id),
                "start_time": start_time,
                "end_time": end_time
            }
        )
        
        return [
            {
                "hour": row.hour,
                "avg_power": row.avg_power,
                "max_power": row.max_power,
                "min_power": row.min_power,
                "total_energy": row.total_energy,
                "sample_count": row.sample_count
            }
            for row in result.fetchall()
        ]
    
    async def get_daily_summary(
        self,
        device_id: str | UUID,
        start_time: datetime,
        end_time: datetime
    ) -> List[dict]:
        """Get daily aggregated energy data."""
        query = text("""
            SELECT 
                date_trunc('day', time) as day,
                AVG(power_watts) as avg_power,
                MAX(power_watts) as max_power,
                SUM(energy_kwh) as total_energy,
                COUNT(*) as sample_count
            FROM energy_logs
            WHERE device_id = :device_id
              AND time >= :start_time
              AND time <= :end_time
            GROUP BY date_trunc('day', time)
            ORDER BY day
        """)
        
        result = await self.db.execute(
            query,
            {
                "device_id": str(device_id),
                "start_time": start_time,
                "end_time": end_time
            }
        )
        
        return [
            {
                "day": row.day,
                "avg_power": row.avg_power,
                "max_power": row.max_power,
                "total_energy": row.total_energy,
                "sample_count": row.sample_count
            }
            for row in result.fetchall()
        ]
    
    async def get_home_total_energy(
        self,
        home_id: str | UUID,
        start_time: datetime,
        end_time: datetime
    ) -> dict:
        """Get total energy consumption for all devices in a home."""
        query = text("""
            SELECT 
                SUM(energy_kwh) as total_energy,
                AVG(power_watts) as avg_power,
                MAX(power_watts) as peak_power
            FROM energy_logs e
            JOIN devices d ON e.device_id = d.id
            WHERE d.home_id = :home_id
              AND e.time >= :start_time
              AND e.time <= :end_time
        """)
        
        result = await self.db.execute(
            query,
            {
                "home_id": str(home_id),
                "start_time": start_time,
                "end_time": end_time
            }
        )
        
        row = result.fetchone()
        return {
            "total_energy_kwh": row.total_energy or 0,
            "avg_power_watts": row.avg_power or 0,
            "peak_power_watts": row.peak_power or 0
        }
    
    async def get_device_usage_hours(
        self,
        device_id: str | UUID,
        start_time: datetime,
        end_time: datetime
    ) -> dict:
        """Calculate device usage hours (time spent ON)."""
        query = text("""
            SELECT 
                COUNT(*) as total_readings,
                SUM(CASE WHEN is_on THEN 1 ELSE 0 END) as on_readings
            FROM energy_logs
            WHERE device_id = :device_id
              AND time >= :start_time
              AND time <= :end_time
        """)
        
        result = await self.db.execute(
            query,
            {
                "device_id": str(device_id),
                "start_time": start_time,
                "end_time": end_time
            }
        )
        
        row = result.fetchone()
        total = row.total_readings or 1
        on_count = row.on_readings or 0
        
        # Assuming readings are taken every 10 seconds
        total_hours = (end_time - start_time).total_seconds() / 3600
        usage_percentage = on_count / total
        
        return {
            "total_hours": total_hours,
            "usage_hours": total_hours * usage_percentage,
            "usage_percentage": usage_percentage * 100
        }
