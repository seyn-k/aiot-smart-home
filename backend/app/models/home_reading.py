"""
Home energy reading model for storing imported dataset data.
Combines device power readings with weather data for AI analysis.
"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, String, Integer, Index, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class HomeReading(Base):
    """
    Combined energy and weather reading from HomeC dataset.
    
    This table stores time-series data with:
    - Total energy consumption and generation
    - Individual device power readings
    - Weather conditions for AI correlation
    
    Optimized for TimescaleDB hypertable with:
    SELECT create_hypertable('home_readings', 'time', 
        chunk_time_interval => INTERVAL '1 day',
        if_not_exists => TRUE
    );
    """
    
    __tablename__ = "home_readings"
    
    # Primary key - timestamp
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        nullable=False,
        index=True
    )
    
    # Link to home (optional - for multi-home support)
    home_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("homes.id", ondelete="CASCADE"),
        nullable=True
    )
    
    # ============================================
    # TOTAL ENERGY METRICS
    # ============================================
    use_kw: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    gen_kw: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    house_overall_kw: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    solar_kw: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    
    # ============================================
    # INDIVIDUAL DEVICE READINGS (kW)
    # ============================================
    dishwasher_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    furnace_1_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    furnace_2_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    home_office_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    fridge_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    wine_cellar_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    garage_door_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    kitchen_12_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    kitchen_14_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    kitchen_38_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    barn_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    well_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    microwave_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    living_room_kw: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    
    # ============================================
    # WEATHER DATA
    # ============================================
    temperature: Mapped[Optional[float]] = mapped_column(Float)
    apparent_temperature: Mapped[Optional[float]] = mapped_column(Float)
    humidity: Mapped[Optional[float]] = mapped_column(Float)
    visibility: Mapped[Optional[float]] = mapped_column(Float)
    pressure: Mapped[Optional[float]] = mapped_column(Float)
    wind_speed: Mapped[Optional[float]] = mapped_column(Float)
    wind_bearing: Mapped[Optional[int]] = mapped_column(Integer)
    cloud_cover: Mapped[Optional[float]] = mapped_column(Float)
    precip_intensity: Mapped[Optional[float]] = mapped_column(Float)
    precip_probability: Mapped[Optional[float]] = mapped_column(Float)
    dew_point: Mapped[Optional[float]] = mapped_column(Float)
    weather_summary: Mapped[Optional[str]] = mapped_column(String(100))
    weather_icon: Mapped[Optional[str]] = mapped_column(String(50))
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_home_readings_time', 'time'),
        Index('idx_home_readings_home_time', 'home_id', 'time'),
    )
    
    def __repr__(self) -> str:
        return f"<HomeReading time={self.time} use={self.use_kw}kW gen={self.gen_kw}kW>"
    
    @property
    def net_consumption(self) -> float:
        """Net energy consumption (use - generation)."""
        return self.use_kw - self.gen_kw
    
    @property
    def total_device_power(self) -> float:
        """Sum of all individual device readings."""
        devices = [
            self.dishwasher_kw, self.furnace_1_kw, self.furnace_2_kw,
            self.home_office_kw, self.fridge_kw, self.wine_cellar_kw,
            self.garage_door_kw, self.kitchen_12_kw, self.kitchen_14_kw,
            self.kitchen_38_kw, self.barn_kw, self.well_kw,
            self.microwave_kw, self.living_room_kw
        ]
        return sum(d or 0 for d in devices)
