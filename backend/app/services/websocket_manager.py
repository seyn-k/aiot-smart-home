"""
WebSocket connection manager for real-time frontend updates.
"""
import json
from typing import Dict, Set, Optional, Any
from datetime import datetime
from fastapi import WebSocket
import structlog

logger = structlog.get_logger(__name__)


class ConnectionManager:
    """
    Manages WebSocket connections for real-time updates to frontend.
    """
    
    def __init__(self):
        # user_id -> set of WebSocket connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # device_id -> set of user_ids subscribed
        self.device_subscriptions: Dict[str, Set[str]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        """Accept and register a WebSocket connection."""
        await websocket.accept()
        
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        self.active_connections[user_id].add(websocket)
        
        logger.info("WebSocket connected", user_id=user_id)
    
    async def disconnect(self, websocket: WebSocket, user_id: str):
        """Handle WebSocket disconnection."""
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
                # Remove from device subscriptions
                for device_id in list(self.device_subscriptions.keys()):
                    self.device_subscriptions[device_id].discard(user_id)
        
        logger.info("WebSocket disconnected", user_id=user_id)
    
    async def disconnect_all(self):
        """Close all WebSocket connections."""
        for user_id, connections in self.active_connections.items():
            for websocket in connections:
                try:
                    await websocket.close()
                except Exception:
                    pass
        self.active_connections.clear()
        self.device_subscriptions.clear()
    
    def subscribe_to_device(self, user_id: str, device_id: str):
        """Subscribe a user to device updates."""
        if device_id not in self.device_subscriptions:
            self.device_subscriptions[device_id] = set()
        self.device_subscriptions[device_id].add(user_id)
    
    def unsubscribe_from_device(self, user_id: str, device_id: str):
        """Unsubscribe a user from device updates."""
        if device_id in self.device_subscriptions:
            self.device_subscriptions[device_id].discard(user_id)
    
    async def send_to_user(self, user_id: str, message: dict):
        """Send message to all connections of a user."""
        if user_id not in self.active_connections:
            return
        
        message["timestamp"] = datetime.utcnow().isoformat()
        disconnected = set()
        
        for websocket in self.active_connections[user_id]:
            try:
                await websocket.send_json(message)
            except Exception:
                disconnected.add(websocket)
        
        # Clean up disconnected sockets
        self.active_connections[user_id] -= disconnected
    
    async def broadcast_device_update(
        self, 
        device_id: str, 
        event: str, 
        data: dict
    ):
        """Broadcast device update to all subscribed users."""
        if device_id not in self.device_subscriptions:
            return
        
        message = {
            "event": event,
            "device_id": device_id,
            "data": data
        }
        
        for user_id in self.device_subscriptions[device_id]:
            await self.send_to_user(user_id, message)
    
    async def broadcast_to_home(
        self, 
        home_id: str, 
        event: str, 
        data: dict,
        user_ids: Set[str]
    ):
        """Broadcast message to all users in a home."""
        message = {
            "event": event,
            "home_id": home_id,
            "data": data
        }
        
        for user_id in user_ids:
            await self.send_to_user(user_id, message)
    
    async def send_automation_notification(
        self,
        user_id: str,
        device_id: str,
        device_name: str,
        action: str,
        reason: str,
        can_undo: bool = True
    ):
        """Send automation execution notification."""
        await self.send_to_user(user_id, {
            "event": "automation_executed",
            "device_id": device_id,
            "data": {
                "device_name": device_name,
                "action": action,
                "reason": reason,
                "can_undo": can_undo,
                "undo_within_seconds": 30 if can_undo else 0
            }
        })


# Global WebSocket manager instance
connection_manager = ConnectionManager()
