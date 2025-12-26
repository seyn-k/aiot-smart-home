"""
Energy usage logging model.
Optimized for time-series data storage with TimescaleDB compatibility.
"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Float, Boolean, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class EnergyLog(Base):
    """
    Energy usage log entry.
    
    This table is designed to be converted to a TimescaleDB hypertable
    for optimal time-series performance with the following SQL:
    
    SELECT create_hypertable('energy_logs', 'time', 
        chunk_time_interval => INTERVAL '1 day',
        if_not_exists => TRUE
    );
    """
    
    __tablename__ = "energy_logs"
    
    # Composite primary key for time-series optimization
    time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        primary_key=True,
        nullable=False,
        index=True
    )
    device_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("devices.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False
    )
    
    # Power metrics
    power_watts: Mapped[float] = mapped_column(Float, nullable=False)
    voltage: Mapped[Optional[float]] = mapped_column(Float)
    current_amps: Mapped[Optional[float]] = mapped_column(Float)
    energy_kwh: Mapped[Optional[float]] = mapped_column(Float)
    power_factor: Mapped[Optional[float]] = mapped_column(Float)
    
    # Device state
    is_on: Mapped[bool] = mapped_column(Boolean, nullable=False)
    
    # Relationships
    device: Mapped["Device"] = relationship("Device", back_populates="energy_logs")
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_energy_logs_device_time', 'device_id', 'time'),
        Index('idx_energy_logs_time_desc', 'time', postgresql_using='btree'),
    )
    
    def __repr__(self) -> str:
        return f"<EnergyLog device={self.device_id} time={self.time} power={self.power_watts}W>"


# Import for relationship reference
from app.models.device import Device
