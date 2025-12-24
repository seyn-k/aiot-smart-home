"""
MQTT Service for IoT device communication.
Handles device commands, telemetry, and status updates.
"""
import json
import asyncio
from typing import Optional, Callable, Dict, Any
from datetime import datetime
import structlog

from app.config import settings

logger = structlog.get_logger(__name__)


class MQTTManager:
    """
    Manages MQTT connections for device communication.
    Uses aiomqtt for async MQTT operations.
    """
    
    def __init__(self):
        self.client = None
        self.connected = False
        self.message_handlers: Dict[str, Callable] = {}
        self._reconnect_task = None
    
    async def connect(self):
        """Connect to MQTT broker."""
        try:
            import aiomqtt
            
            self.client = aiomqtt.Client(
                hostname=settings.mqtt_broker_host,
                port=settings.mqtt_broker_port,
                username=settings.mqtt_username or None,
                password=settings.mqtt_password or None,
                identifier="aiot-backend-main"
            )
            
            # Start message listener in background
            self._reconnect_task = asyncio.create_task(self._message_loop())
            self.connected = True
            
            logger.info("MQTT connected", broker=settings.mqtt_broker_host)
            
        except ImportError:
            logger.warning("aiomqtt not installed, MQTT disabled")
            self.connected = False
        except Exception as e:
            logger.error("MQTT connection failed", error=str(e))
            self.connected = False
    
    async def disconnect(self):
        """Disconnect from MQTT broker."""
        if self._reconnect_task:
            self._reconnect_task.cancel()
            try:
                await self._reconnect_task
            except asyncio.CancelledError:
                pass
        
        self.connected = False
        logger.info("MQTT disconnected")
    
    async def _message_loop(self):
        """Background task to handle incoming MQTT messages."""
        import aiomqtt
        
        while True:
            try:
                async with aiomqtt.Client(
                    hostname=settings.mqtt_broker_host,
                    port=settings.mqtt_broker_port,
                    username=settings.mqtt_username or None,
                    password=settings.mqtt_password or None,
                    identifier="aiot-backend-listener"
                ) as client:
                    # Subscribe to all device topics
                    await client.subscribe("home/+/devices/+/telemetry")
                    await client.subscribe("home/+/devices/+/status")
                    await client.subscribe("home/+/devices/+/response")
                    
                    async for message in client.messages:
                        await self._handle_message(message)
                        
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("MQTT message loop error", error=str(e))
                await asyncio.sleep(5)  # Reconnect delay
    
    async def _handle_message(self, message):
        """Process incoming MQTT message."""
        try:
            topic = str(message.topic)
            payload = json.loads(message.payload.decode())
            
            # Parse topic to extract device info
            parts = topic.split("/")
            if len(parts) >= 5:
                home_id = parts[1]
                device_id = parts[3]
                message_type = parts[4]
                
                if message_type == "telemetry":
                    await self._handle_telemetry(device_id, payload)
                elif message_type == "status":
                    await self._handle_status(device_id, payload)
                elif message_type == "response":
                    await self._handle_response(device_id, payload)
                    
        except Exception as e:
            logger.error("Failed to process MQTT message", error=str(e))
    
    async def _handle_telemetry(self, device_id: str, data: dict):
        """Handle device telemetry data."""
        logger.debug("Telemetry received", device_id=device_id, power=data.get("power_watts"))
        
        # Store in database via Kafka or direct insert
        # For now, we'll emit to registered handlers
        if "telemetry" in self.message_handlers:
            await self.message_handlers["telemetry"](device_id, data)
    
    async def _handle_status(self, device_id: str, data: dict):
        """Handle device status update."""
        logger.debug("Status update", device_id=device_id, status=data.get("status"))
        
        if "status" in self.message_handlers:
            await self.message_handlers["status"](device_id, data)
    
    async def _handle_response(self, device_id: str, data: dict):
        """Handle device command response."""
        logger.debug("Command response", device_id=device_id, success=data.get("success"))
        
        if "response" in self.message_handlers:
            await self.message_handlers["response"](device_id, data)
    
    async def send_device_command(
        self,
        device_id: str,
        mqtt_topic: str,
        action: str,
        message_id: str,
        source: str = "user",
        params: Optional[Dict[str, Any]] = None
    ):
        """Send command to device via MQTT."""
        if not self.connected:
            logger.warning("MQTT not connected, command not sent")
            return False
        
        payload = {
            "action": action,
            "message_id": message_id,
            "source": source,
            "timestamp": datetime.utcnow().isoformat(),
            "params": params or {}
        }
        
        try:
            import aiomqtt
            
            async with aiomqtt.Client(
                hostname=settings.mqtt_broker_host,
                port=settings.mqtt_broker_port,
                username=settings.mqtt_username or None,
                password=settings.mqtt_password or None,
            ) as client:
                await client.publish(mqtt_topic, json.dumps(payload))
                
            logger.info("Command sent", device_id=device_id, action=action)
            return True
            
        except Exception as e:
            logger.error("Failed to send command", device_id=device_id, error=str(e))
            return False
    
    def register_handler(self, message_type: str, handler: Callable):
        """Register a handler for a message type."""
        self.message_handlers[message_type] = handler


# Global MQTT manager instance
mqtt_manager = MQTTManager()
