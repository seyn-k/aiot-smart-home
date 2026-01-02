"""
API v1 router - aggregates all API endpoints.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth, users, homes, devices, energy, automation, ai, websocket,
    rooms, scenes, logs, dashboard, readings
)

router = APIRouter()

# Include all endpoint routers
router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(users.router, prefix="/users", tags=["Users"])
router.include_router(homes.router, prefix="/homes", tags=["Homes"])
router.include_router(rooms.router, prefix="/rooms", tags=["Rooms"])
router.include_router(devices.router, prefix="/devices", tags=["Devices"])
router.include_router(scenes.router, prefix="/scenes", tags=["Scenes"])
router.include_router(energy.router, prefix="/energy", tags=["Energy"])
router.include_router(automation.router, prefix="/automations", tags=["Automations"])
router.include_router(ai.router, prefix="/ai", tags=["AI/ML"])
router.include_router(logs.router, prefix="/logs", tags=["Activity Logs"])
router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
router.include_router(readings.router, tags=["Home Readings"])
router.include_router(websocket.router, tags=["WebSocket"])


