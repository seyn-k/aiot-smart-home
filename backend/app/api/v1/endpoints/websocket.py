"""
WebSocket endpoint for real-time frontend communication.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from app.core.database import get_db
from app.core.security import decode_token, TokenType
from app.repositories.user_repository import UserRepository
from app.services.websocket_manager import connection_manager

logger = structlog.get_logger(__name__)
router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...)
):
    """
    WebSocket endpoint for real-time updates.
    
    Connect with: ws://localhost:8000/api/v1/ws?token=<jwt_token>
    
    Events sent to client:
    - device_status: Device state changes
    - energy_update: Real-time power readings
    - automation_executed: Automation actions taken
    - notification: General notifications
    """
    # Validate token
    payload = decode_token(token)
    if not payload or payload.type != TokenType.ACCESS:
        await websocket.close(code=4001, reason="Invalid token")
        return
    
    user_id = payload.sub
    
    # Accept connection
    await connection_manager.connect(websocket, user_id)
    
    try:
        # Send connection confirmation
        await websocket.send_json({
            "event": "connected",
            "message": "WebSocket connection established"
        })
        
        # Listen for client messages
        while True:
            data = await websocket.receive_json()
            await handle_client_message(websocket, user_id, data)
            
    except WebSocketDisconnect:
        await connection_manager.disconnect(websocket, user_id)
    except Exception as e:
        logger.error("WebSocket error", user_id=user_id, error=str(e))
        await connection_manager.disconnect(websocket, user_id)


async def handle_client_message(websocket: WebSocket, user_id: str, data: dict):
    """Handle incoming WebSocket messages from client."""
    action = data.get("action")
    
    if action == "subscribe_device":
        device_id = data.get("device_id")
        if device_id:
            connection_manager.subscribe_to_device(user_id, device_id)
            await websocket.send_json({
                "event": "subscribed",
                "device_id": device_id
            })
    
    elif action == "unsubscribe_device":
        device_id = data.get("device_id")
        if device_id:
            connection_manager.unsubscribe_from_device(user_id, device_id)
            await websocket.send_json({
                "event": "unsubscribed",
                "device_id": device_id
            })
    
    elif action == "ping":
        await websocket.send_json({"event": "pong"})
