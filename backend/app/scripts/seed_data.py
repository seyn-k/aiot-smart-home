"""
Seed script to populate the database with initial data matching frontend mock data.
Run this script to set up demo data for development and testing.

Usage:
    python -m app.scripts.seed_data
"""
import asyncio
import uuid
from datetime import datetime, timedelta
import random

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.core.security import hash_password
from app.models import (
    User, Home, HomeMembership, Device, Room, Scene,
    AutomationRule, ActivityLog, EnergyLog
)
from app.models.device import DeviceType, DeviceStatus
from app.models.automation import TriggerType, ActionType
from app.models.activity_log import LogType, LogCategory
from app.core.database import Base


# Demo user data
DEMO_USER = {
    "email": "john@smarthome.demo",
    "password": "demo123456",
    "full_name": "John Doe",
    "phone": "+1234567890",
    "timezone": "America/New_York"
}

# Rooms matching frontend
ROOMS = [
    {"name": "Living Room", "slug": "living-room", "room_type": "living_room", "icon": "sofa", "floor": 0},
    {"name": "Kitchen", "slug": "kitchen", "room_type": "kitchen", "icon": "utensils", "floor": 0},
    {"name": "Bedroom", "slug": "bedroom", "room_type": "bedroom", "icon": "bed", "floor": 1},
    {"name": "Garage", "slug": "garage", "room_type": "garage", "icon": "car", "floor": 0},
]

# Devices matching frontend mock data
DEVICES = [
    # Living Room
    {"device_id": "lr-light", "name": "Main Lights", "type": DeviceType.LIGHT, "room": "Living Room", "is_on": True, "power_rating": 60},
    {"device_id": "lr-ac", "name": "Air Conditioner", "type": DeviceType.HVAC, "room": "Living Room", "is_on": False, "power_rating": 2000, "metadata": {"temperature": 24, "mode": "cool"}},
    {"device_id": "lr-tv", "name": "Smart TV", "type": DeviceType.PLUG, "room": "Living Room", "is_on": False, "power_rating": 150},
    {"device_id": "lr-speaker", "name": "HomePod", "type": DeviceType.PLUG, "room": "Living Room", "is_on": True, "power_rating": 20, "metadata": {"volume": 50}},
    
    # Kitchen
    {"device_id": "k-light-main", "name": "Ceiling Lights", "type": DeviceType.LIGHT, "room": "Kitchen", "is_on": True, "power_rating": 80},
    {"device_id": "k-light-cabinet", "name": "Cabinet Lights", "type": DeviceType.LIGHT, "room": "Kitchen", "is_on": False, "power_rating": 30},
    {"device_id": "k-fridge", "name": "Smart Fridge", "type": DeviceType.PLUG, "room": "Kitchen", "is_on": True, "power_rating": 150},
    
    # Bedroom
    {"device_id": "br-light", "name": "Mood Lights", "type": DeviceType.LIGHT, "room": "Bedroom", "is_on": False, "power_rating": 40, "metadata": {"brightness": 70}},
    {"device_id": "br-fan", "name": "Smart Fan", "type": DeviceType.FAN, "room": "Bedroom", "is_on": True, "power_rating": 50},
    {"device_id": "br-speaker", "name": "Speaker", "type": DeviceType.PLUG, "room": "Bedroom", "is_on": False, "power_rating": 15},
    {"device_id": "br-lock", "name": "Door Lock", "type": DeviceType.SWITCH, "room": "Bedroom", "is_on": True, "power_rating": 5, "metadata": {"lockState": "locked"}},
    
    # Garage
    {"device_id": "g-light", "name": "Garage Light", "type": DeviceType.LIGHT, "room": "Garage", "is_on": False, "power_rating": 100},
    {"device_id": "g-door", "name": "Garage Door", "type": DeviceType.SWITCH, "room": "Garage", "is_on": False, "power_rating": 500},
]

# Scenes matching frontend
SCENES = [
    {
        "name": "Morning Scene",
        "description": "Brighten up your day with optimal lighting and comfortable temperature",
        "icon": "sunrise",
        "is_favorite": True,
        "actions": [
            {"device_slug": "br-light", "state": {"isOn": True, "brightness": 70}},
            {"device_slug": "k-light-main", "state": {"isOn": True}},
            {"device_slug": "lr-ac", "state": {"isOn": True, "temperature": 22}}
        ]
    },
    {
        "name": "Night Mode",
        "description": "Dim lights and secure the home for a good night's sleep",
        "icon": "moon",
        "is_favorite": True,
        "actions": [
            {"device_slug": "lr-light", "state": {"isOn": False}},
            {"device_slug": "k-light-main", "state": {"isOn": False}},
            {"device_slug": "br-light", "state": {"isOn": True, "brightness": 20}},
            {"device_slug": "br-lock", "state": {"isOn": True}}
        ]
    },
    {
        "name": "Away Mode",
        "description": "Turn off all devices and arm security when leaving home",
        "icon": "home",
        "is_favorite": False,
        "actions": [
            {"device_slug": "lr-light", "state": {"isOn": False}},
            {"device_slug": "lr-ac", "state": {"isOn": False}},
            {"device_slug": "k-light-main", "state": {"isOn": False}},
            {"device_slug": "br-light", "state": {"isOn": False}}
        ]
    }
]

# Automations matching frontend
AUTOMATIONS = [
    {
        "name": "Energy Saver",
        "description": "Turn off AC when no motion detected for 30 mins",
        "trigger_type": TriggerType.SENSOR,
        "trigger_config": {"sensor_type": "motion", "condition": "no_motion", "duration_minutes": 30},
        "action_type": ActionType.TURN_OFF,
        "action_config": {},
        "target_device_slugs": ["lr-ac"],
        "is_enabled": True,
        "priority": 1
    },
    {
        "name": "Security Watch",
        "description": "Lock doors at 11:00 PM if unlocked",
        "trigger_type": TriggerType.SCHEDULE,
        "trigger_config": {"cron": "0 23 * * *", "time": "23:00"},
        "action_type": ActionType.TURN_ON,
        "action_config": {},
        "target_device_slugs": ["br-lock"],
        "is_enabled": True,
        "priority": 2
    },
    {
        "name": "Wake Up",
        "description": "Slowly brighten lights at 6:30 AM",
        "trigger_type": TriggerType.SCHEDULE,
        "trigger_config": {"cron": "30 6 * * 1-5", "time": "06:30", "days": ["mon", "tue", "wed", "thu", "fri"]},
        "action_type": ActionType.TURN_ON,
        "action_config": {"brightness": 70, "transition_minutes": 15},
        "target_device_slugs": ["br-light"],
        "is_enabled": True,
        "priority": 3
    },
    {
        "name": "Vacation Mode",
        "description": "Randomize lights between 7PM and 11PM",
        "trigger_type": TriggerType.SCHEDULE,
        "trigger_config": {"cron": "0 19-23 * * *", "start_time": "19:00", "end_time": "23:00"},
        "action_type": ActionType.CUSTOM,
        "action_config": {"action": "randomize", "devices": ["lr-light", "k-light-main", "br-light"]},
        "target_device_slugs": ["lr-light", "k-light-main", "br-light"],
        "is_enabled": False,
        "priority": 4
    }
]

# Sample activity logs
ACTIVITY_LOGS = [
    {"type": LogType.WARNING, "category": LogCategory.AI, "message": "Unusual energy consumption detected in Kitchen during late hours", "details": {"room": "Kitchen", "spike_percent": 40}},
    {"type": LogType.SUCCESS, "category": LogCategory.AUTOMATION, "message": "Energy Saver automation triggered - AC turned off", "details": {"automation": "Energy Saver", "device": "lr-ac"}},
    {"type": LogType.INFO, "category": LogCategory.DEVICE, "message": "Smart TV firmware updated to v2.1.0", "details": {"device": "lr-tv", "version": "2.1.0"}},
    {"type": LogType.SUCCESS, "category": LogCategory.SECURITY, "message": "Security system armed for the night", "details": {"triggered_by": "automation"}},
    {"type": LogType.INFO, "category": LogCategory.SYSTEM, "message": "Weekly energy report generated", "details": {"total_kwh": 87.5, "cost_usd": 13.12}},
]


async def seed_database():
    """Main seeding function."""
    print("🌱 Starting database seeding...")
    
    # Create engine and session
    engine = create_async_engine(settings.database_url, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with engine.begin() as conn:
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
    
    async with async_session() as session:
        try:
            # Check if demo user already exists
            from sqlalchemy import select
            result = await session.execute(
                select(User).where(User.email == DEMO_USER["email"])
            )
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                print("⚠️  Demo user already exists. Skipping seed.")
                return
            
            # Create demo user
            print("👤 Creating demo user...")
            user = User(
                email=DEMO_USER["email"],
                password_hash=hash_password(DEMO_USER["password"]),
                full_name=DEMO_USER["full_name"],
                phone=DEMO_USER["phone"],
                timezone=DEMO_USER["timezone"],
                is_active=True,
                is_verified=True
            )
            session.add(user)
            await session.flush()
            
            # Create home
            print("🏠 Creating smart home...")
            home = Home(
                user_id=user.id,
                name="My Smart Home",
                address="123 Tech Street, Smart City",
                latitude=40.7128,
                longitude=-74.0060,
                timezone="America/New_York",
                settings={
                    "security_armed": True,
                    "eco_mode": False,
                    "night_mode": False,
                    "vacation_mode": False
                }
            )
            session.add(home)
            await session.flush()
            
            # Create owner membership
            membership = HomeMembership(
                user_id=user.id,
                home_id=home.id,
                role="owner",
                accepted_at=datetime.utcnow()
            )
            session.add(membership)
            
            # Create rooms
            print("🚪 Creating rooms...")
            room_objects = {}
            for room_data in ROOMS:
                room = Room(
                    home_id=home.id,
                    name=room_data["name"],
                    slug=room_data["slug"],
                    room_type=room_data["room_type"],
                    icon=room_data["icon"],
                    floor=room_data["floor"]
                )
                session.add(room)
                room_objects[room_data["name"]] = room
            await session.flush()
            
            # Create devices
            print("💡 Creating devices...")
            device_objects = {}
            for dev_data in DEVICES:
                device = Device(
                    home_id=home.id,
                    device_type=dev_data["type"],
                    name=dev_data["name"],
                    mqtt_topic=f"smarthome/{home.id}/devices/{dev_data['device_id']}",
                    status=DeviceStatus.ONLINE,
                    is_on=dev_data["is_on"],
                    power_rating_watts=dev_data["power_rating"],
                    room=dev_data["room"],
                    manufacturer="SmartHome Inc.",
                    model="SH-" + dev_data["device_id"].upper(),
                    firmware_version="1.0.0",
                    mac_address=f"{random.randint(0,255):02x}:{random.randint(0,255):02x}:{random.randint(0,255):02x}:{random.randint(0,255):02x}:{random.randint(0,255):02x}:{random.randint(0,255):02x}",
                    device_metadata=dev_data.get("metadata", {}),
                    last_seen_at=datetime.utcnow()
                )
                session.add(device)
                device_objects[dev_data["device_id"]] = device
            await session.flush()
            
            # Create scenes
            print("🎬 Creating scenes...")
            for scene_data in SCENES:
                # Map device slugs to actual device IDs
                actions = []
                for action in scene_data["actions"]:
                    if action["device_slug"] in device_objects:
                        actions.append({
                            "device_id": str(device_objects[action["device_slug"]].id),
                            "state": action["state"]
                        })
                
                scene = Scene(
                    home_id=home.id,
                    name=scene_data["name"],
                    description=scene_data["description"],
                    icon=scene_data["icon"],
                    is_favorite=scene_data["is_favorite"],
                    actions=actions,
                    created_by=user.id
                )
                session.add(scene)
            
            # Create automations
            print("⚙️ Creating automations...")
            for auto_data in AUTOMATIONS:
                # Map device slugs to IDs
                target_ids = [
                    str(device_objects[slug].id)
                    for slug in auto_data["target_device_slugs"]
                    if slug in device_objects
                ]
                
                automation = AutomationRule(
                    home_id=home.id,
                    name=auto_data["name"],
                    description=auto_data["description"],
                    trigger_type=auto_data["trigger_type"],
                    trigger_config=auto_data["trigger_config"],
                    action_type=auto_data["action_type"],
                    action_config=auto_data["action_config"],
                    target_device_ids=target_ids,
                    is_enabled=auto_data["is_enabled"],
                    priority=auto_data["priority"]
                )
                session.add(automation)
            
            # Create activity logs
            print("📋 Creating activity logs...")
            for i, log_data in enumerate(ACTIVITY_LOGS):
                log = ActivityLog(
                    home_id=home.id,
                    log_type=log_data["type"],
                    category=log_data["category"],
                    message=log_data["message"],
                    details=log_data["details"],
                    created_at=datetime.utcnow() - timedelta(hours=i * 2)
                )
                session.add(log)
            
            # Create sample energy logs for the past week
            print("⚡ Creating energy logs...")
            now = datetime.utcnow()
            for device in device_objects.values():
                for hours_ago in range(0, 168, 1):  # 7 days of hourly data
                    timestamp = now - timedelta(hours=hours_ago)
                    # Simulate realistic power usage patterns
                    base_power = device.power_rating_watts or 50
                    
                    # Vary power based on time of day
                    hour = timestamp.hour
                    if 7 <= hour <= 9 or 18 <= hour <= 22:
                        multiplier = random.uniform(0.7, 1.0)  # High usage
                    elif 23 <= hour or hour <= 6:
                        multiplier = random.uniform(0.1, 0.3)  # Low usage
                    else:
                        multiplier = random.uniform(0.3, 0.6)  # Medium usage
                    
                    power = base_power * multiplier * (1 if device.is_on else 0.1)
                    
                    energy_log = EnergyLog(
                        device_id=device.id,
                        time=timestamp,
                        power_watts=power,
                        voltage=random.uniform(118, 122),
                        current_amps=power / 120,
                        energy_kwh=power / 1000,
                        power_factor=random.uniform(0.85, 0.98),
                        is_on=random.random() > 0.3 if device.is_on else random.random() > 0.8
                    )
                    session.add(energy_log)
            
            await session.commit()
            
            print("\n✅ Database seeded successfully!")
            print("\n📧 Demo Login Credentials:")
            print(f"   Email: {DEMO_USER['email']}")
            print(f"   Password: {DEMO_USER['password']}")
            print(f"\n🏠 Created:")
            print(f"   - 1 User (John Doe)")
            print(f"   - 1 Home (My Smart Home)")
            print(f"   - {len(ROOMS)} Rooms")
            print(f"   - {len(DEVICES)} Devices")
            print(f"   - {len(SCENES)} Scenes")
            print(f"   - {len(AUTOMATIONS)} Automations")
            print(f"   - {len(ACTIVITY_LOGS)} Activity Logs")
            print(f"   - ~1176 Energy Log entries (7 days)")
            
        except Exception as e:
            await session.rollback()
            print(f"❌ Error seeding database: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(seed_database())
