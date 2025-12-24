"""
API v1 router - aggregates all API endpoints.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, homes, devices, energy, automation, ai, websocket

router = APIRouter()

# Include all endpoint routers
router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(users.router, prefix="/users", tags=["Users"])
router.include_router(homes.router, prefix="/homes", tags=["Homes"])
router.include_router(devices.router, prefix="/devices", tags=["Devices"])
router.include_router(energy.router, prefix="/energy", tags=["Energy"])
router.include_router(automation.router, prefix="/automation", tags=["Automation"])
router.include_router(ai.router, prefix="/ai", tags=["AI/ML"])
router.include_router(websocket.router, tags=["WebSocket"])
