"""
Database seed script for AIoT Smart Home.
Creates sample homes, rooms, devices, and energy data.
"""
import asyncio
import random
from datetime import datetime, timedelta
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.database import async_session_factory
from app.models.user import User, Home, Room, HomeMembership
from app.models.device import Device
from app.models.energy import EnergyLog
from app.core.security import hash_password


# Sample device configurations
SAMPLE_DEVICES = [
    {"name": "Living Room AC", "type": "air_conditioner", "room": "Living Room", "power_range": (800, 1500), "always_on": False},
    {"name": "Smart TV", "type": "smart_tv", "room": "Living Room", "power_range": (80, 150), "always_on": False},
    {"name": "LED Lights", "type": "smart_light", "room": "Living Room", "power_range": (10, 50), "always_on": False},
    {"name": "Kitchen Lights", "type": "smart_light", "room": "Kitchen", "power_range": (15, 60), "always_on": False},
    {"name": "Smart Fridge", "type": "refrigerator", "room": "Kitchen", "power_range": (100, 200), "always_on": True},
    {"name": "Microwave", "type": "microwave", "room": "Kitchen", "power_range": (800, 1200), "always_on": False},
    {"name": "Water Heater", "type": "water_heater", "room": "Bathroom", "power_range": (2000, 3500), "always_on": False},
    {"name": "Bedroom AC", "type": "air_conditioner", "room": "Bedroom", "power_range": (600, 1200), "always_on": False},
    {"name": "Bedroom Lights", "type": "smart_light", "room": "Bedroom", "power_range": (10, 40), "always_on": False},
    {"name": "Router", "type": "router", "room": "Living Room", "power_range": (10, 20), "always_on": True},
]

ROOMS = ["Living Room", "Kitchen", "Bedroom", "Bathroom", "Garage"]


async def create_sample_user(db: AsyncSession) -> User:
    """Create or get a sample user."""
    # Check if user exists
    result = await db.execute(
        text("SELECT * FROM users WHERE email = :email"),
        {"email": "demo@smarthome.io"}
    )
    existing = result.fetchone()
    
    if existing:
        print("✓ Demo user already exists")
        return existing
    
    # Create new user
    user = User(
        id=uuid4(),
        email="demo@smarthome.io",
        password_hash=hash_password("Demo123!"),
        full_name="Demo User",
        is_active=True,
        is_verified=True
    )
    db.add(user)
    await db.flush()
    print("✓ Created demo user: demo@smarthome.io / Demo123!")
    return user


async def create_sample_home(db: AsyncSession, user_id) -> Home:
    """Create a sample home with rooms."""
    # Check existing
    result = await db.execute(
        text("SELECT * FROM homes WHERE user_id = :user_id LIMIT 1"),
        {"user_id": str(user_id)}
    )
    existing = result.fetchone()
    
    if existing:
        print("✓ Home already exists")
        return existing
    
    home = Home(
        id=uuid4(),
        user_id=user_id,
        name="Smart Home",
        address="123 Tech Street, Smart City",
        timezone="Asia/Kolkata"
    )
    db.add(home)
    await db.flush()
    
    # Add ownership
    membership = HomeMembership(
        user_id=user_id,
        home_id=home.id,
        role="owner"
    )
    db.add(membership)
    await db.flush()
    
    print(f"✓ Created home: {home.name}")
    return home


async def create_rooms(db: AsyncSession, home_id) -> dict:
    """Create rooms for the home."""
    room_map = {}
    
    for room_name in ROOMS:
        room = Room(
            id=uuid4(),
            home_id=home_id,
            name=room_name
        )
        db.add(room)
        room_map[room_name] = room.id
    
    await db.flush()
    print(f"✓ Created {len(ROOMS)} rooms")
    return room_map


async def create_devices(db: AsyncSession, home_id, room_map: dict) -> list:
    """Create sample devices."""
    devices = []
    
    for device_config in SAMPLE_DEVICES:
        room_id = room_map.get(device_config["room"])
        
        device = Device(
            id=uuid4(),
            home_id=home_id,
            room_id=room_id,
            name=device_config["name"],
            device_type=device_config["type"],
            is_online=True,
            is_on=device_config["always_on"] or random.random() > 0.5,
            current_power_watts=random.uniform(*device_config["power_range"]) if device_config["always_on"] else 0
        )
        db.add(device)
        devices.append((device, device_config))
    
    await db.flush()
    print(f"✓ Created {len(devices)} devices")
    return devices


async def generate_energy_history(db: AsyncSession, devices: list):
    """Generate 7 days of energy history."""
    now = datetime.utcnow()
    
    energy_logs = []
    for device, config in devices:
        # Generate data for past 7 days, every 15 minutes
        for day_offset in range(7):
            for hour in range(24):
                for minute in [0, 15, 30, 45]:
                    timestamp = now - timedelta(days=day_offset, hours=hour, minutes=minute)
                    
                    # Simulate usage patterns
                    is_on = config["always_on"]
                    if not is_on:
                        # More likely to be on during evening hours
                        if 6 <= hour <= 22:
                            is_on = random.random() > 0.4
                        else:
                            is_on = random.random() > 0.8
                    
                    power = random.uniform(*config["power_range"]) if is_on else 0
                    
                    # EnergyLog uses 'time' not 'timestamp', and has composite primary key (no 'id')
                    log = EnergyLog(
                        time=timestamp,  # Changed from timestamp
                        device_id=device.id,
                        power_watts=power,
                        voltage=220 + random.uniform(-5, 5),
                        current_amps=power / 220 if power > 0 else 0,
                        energy_kwh=power / 1000 * 0.25,  # 15 min = 0.25 hr
                        is_on=is_on
                    )
                    energy_logs.append(log)
    
    # Bulk insert
    db.add_all(energy_logs)
    await db.flush()
    print(f"✓ Generated {len(energy_logs)} energy log entries")


async def seed_database():
    """Main seed function."""
    print("\n" + "="*50)
    print("🌱 AIoT Smart Home - Database Seeder")
    print("="*50 + "\n")
    
    async with async_session_factory() as db:
        try:
            # Create sample data
            user = await create_sample_user(db)
            user_id = user.id if hasattr(user, 'id') else user[0]
            
            home = await create_sample_home(db, user_id)
            home_id = home.id if hasattr(home, 'id') else home[0]
            
            room_map = await create_rooms(db, home_id)
            devices = await create_devices(db, home_id, room_map)
            
            # Generate historical data (this can take a while)
            print("\n⏳ Generating energy history (this may take a moment)...")
            await generate_energy_history(db, devices)
            
            await db.commit()
            
            print("\n" + "="*50)
            print("✅ Database seeded successfully!")
            print("="*50)
            print("\n📧 Demo Login Credentials:")
            print("   Email: demo@smarthome.io")
            print("   Password: Demo123!")
            print("\n")
            
        except Exception as e:
            await db.rollback()
            print(f"\n❌ Error seeding database: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(seed_database())
