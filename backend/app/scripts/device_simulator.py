"""
IoT Device Simulator for testing the AIoT Smart Home backend.

This simulator creates virtual IoT devices that:
- Connect to the MQTT broker
- Publish realistic sensor data (temperature, motion, energy)
- Respond to commands from the backend
- Simulate device online/offline states

Usage:
    python -m app.scripts.device_simulator --devices 10
"""
import asyncio
import json
import random
import argparse
from datetime import datetime
from typing import Dict, List, Optional
import paho.mqtt.client as mqtt


# Configuration
DEFAULT_BROKER_HOST = "localhost"
DEFAULT_BROKER_PORT = 1883
HOME_ID = "demo-home-id"  # This should match your seeded home


class SimulatedDevice:
    """Represents a simulated IoT device."""
    
    def __init__(
        self,
        device_id: str,
        device_type: str,
        room: str,
        power_rating: int = 100,
        home_id: str = HOME_ID
    ):
        self.device_id = device_id
        self.device_type = device_type
        self.room = room
        self.power_rating = power_rating
        self.home_id = home_id
        
        # Device state
        self.is_on = random.choice([True, False])
        self.is_online = True
        self.brightness = random.randint(50, 100) if device_type == "light" else None
        self.temperature = random.randint(18, 26) if device_type in ["ac", "thermostat"] else None
        self.motion_detected = False
        
        # MQTT topics
        self.base_topic = f"smarthome/{home_id}/devices/{device_id}"
        self.state_topic = f"{self.base_topic}/state"
        self.command_topic = f"{self.base_topic}/command"
        self.telemetry_topic = f"{self.base_topic}/telemetry"
    
    def get_current_power(self) -> float:
        """Calculate current power consumption."""
        if not self.is_on:
            return random.uniform(0, 2)  # Standby power
        
        base = self.power_rating
        
        if self.device_type == "light" and self.brightness:
            base = (self.brightness / 100) * self.power_rating
        
        # Add some variation
        return base * random.uniform(0.9, 1.1)
    
    def get_telemetry(self) -> dict:
        """Generate telemetry data."""
        power = self.get_current_power()
        voltage = random.uniform(118, 122)
        
        telemetry = {
            "device_id": self.device_id,
            "power_watts": round(power, 2),
            "voltage": round(voltage, 1),
            "current_amps": round(power / voltage, 3),
            "energy_kwh": round(power / 1000, 4),
            "power_factor": round(random.uniform(0.85, 0.98), 2),
            "is_on": self.is_on,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if self.device_type == "light" and self.brightness is not None:
            telemetry["brightness"] = self.brightness
        
        if self.device_type in ["ac", "thermostat"] and self.temperature is not None:
            telemetry["temperature"] = self.temperature
            telemetry["target_temperature"] = self.temperature
            telemetry["room_temperature"] = round(self.temperature + random.uniform(-2, 2), 1)
        
        if self.device_type == "sensor":
            telemetry["motion_detected"] = self.motion_detected
            telemetry["ambient_light"] = random.randint(0, 1000)
            telemetry["humidity"] = random.randint(30, 70)
        
        return telemetry
    
    def get_state(self) -> dict:
        """Get current device state."""
        state = {
            "device_id": self.device_id,
            "is_on": self.is_on,
            "is_online": self.is_online,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if self.brightness is not None:
            state["brightness"] = self.brightness
        if self.temperature is not None:
            state["temperature"] = self.temperature
        
        return state
    
    def handle_command(self, command: dict) -> dict:
        """Handle a command from the backend."""
        action = command.get("action", "").lower()
        response = {
            "device_id": self.device_id,
            "message_id": command.get("message_id"),
            "success": True,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if action == "turn_on":
            self.is_on = True
            response["message"] = "Device turned on"
        elif action == "turn_off":
            self.is_on = False
            response["message"] = "Device turned off"
        elif action == "toggle":
            self.is_on = not self.is_on
            response["message"] = f"Device toggled {'on' if self.is_on else 'off'}"
        elif action == "set_brightness":
            self.brightness = max(0, min(100, command.get("value", 100)))
            response["message"] = f"Brightness set to {self.brightness}%"
        elif action == "set_temperature":
            self.temperature = max(16, min(30, command.get("value", 22)))
            response["message"] = f"Temperature set to {self.temperature}°C"
        else:
            response["success"] = False
            response["message"] = f"Unknown action: {action}"
        
        response["new_state"] = self.get_state()
        return response


class DeviceSimulator:
    """MQTT-based IoT device simulator."""
    
    def __init__(
        self,
        broker_host: str = DEFAULT_BROKER_HOST,
        broker_port: int = DEFAULT_BROKER_PORT,
        home_id: str = HOME_ID
    ):
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.home_id = home_id
        self.devices: Dict[str, SimulatedDevice] = {}
        self.client: Optional[mqtt.Client] = None
        self.running = False
    
    def add_device(self, device: SimulatedDevice):
        """Add a device to the simulator."""
        self.devices[device.device_id] = device
        print(f"📱 Added device: {device.device_id} ({device.device_type}) in {device.room}")
    
    def create_default_devices(self):
        """Create default devices matching the frontend mock data."""
        devices_config = [
            # Living Room
            ("lr-light", "light", "Living Room", 60),
            ("lr-ac", "ac", "Living Room", 2000),
            ("lr-tv", "plug", "Living Room", 150),
            ("lr-speaker", "plug", "Living Room", 20),
            
            # Kitchen
            ("k-light-main", "light", "Kitchen", 80),
            ("k-light-cabinet", "light", "Kitchen", 30),
            ("k-fridge", "plug", "Kitchen", 150),
            
            # Bedroom
            ("br-light", "light", "Bedroom", 40),
            ("br-fan", "fan", "Bedroom", 50),
            ("br-speaker", "plug", "Bedroom", 15),
            ("br-lock", "switch", "Bedroom", 5),
            
            # Garage
            ("g-light", "light", "Garage", 100),
            ("g-door", "switch", "Garage", 500),
            
            # Sensors
            ("lr-motion", "sensor", "Living Room", 1),
            ("br-motion", "sensor", "Bedroom", 1),
            ("k-motion", "sensor", "Kitchen", 1),
        ]
        
        for device_id, device_type, room, power in devices_config:
            device = SimulatedDevice(
                device_id=device_id,
                device_type=device_type,
                room=room,
                power_rating=power,
                home_id=self.home_id
            )
            self.add_device(device)
    
    def on_connect(self, client, userdata, flags, rc):
        """Handle MQTT connection."""
        if rc == 0:
            print(f"✅ Connected to MQTT broker at {self.broker_host}:{self.broker_port}")
            
            # Subscribe to command topics for all devices
            for device_id, device in self.devices.items():
                client.subscribe(device.command_topic)
                print(f"   📡 Subscribed to {device.command_topic}")
        else:
            print(f"❌ Connection failed with code {rc}")
    
    def on_message(self, client, userdata, msg):
        """Handle incoming MQTT messages (commands)."""
        try:
            topic = msg.topic
            payload = json.loads(msg.payload.decode())
            
            # Find the device this command is for
            for device_id, device in self.devices.items():
                if topic == device.command_topic:
                    print(f"📥 Command received for {device_id}: {payload.get('action')}")
                    
                    # Process command
                    response = device.handle_command(payload)
                    
                    # Publish response
                    response_topic = f"{device.base_topic}/response"
                    client.publish(response_topic, json.dumps(response))
                    
                    # Publish new state
                    client.publish(device.state_topic, json.dumps(device.get_state()))
                    
                    print(f"📤 Response sent: {response.get('message')}")
                    break
                    
        except Exception as e:
            print(f"❌ Error processing message: {e}")
    
    async def start(self):
        """Start the simulator."""
        self.running = True
        
        # Setup MQTT client
        self.client = mqtt.Client(client_id=f"device-simulator-{random.randint(1000, 9999)}")
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        
        try:
            self.client.connect(self.broker_host, self.broker_port, 60)
            self.client.loop_start()
        except Exception as e:
            print(f"❌ Failed to connect to MQTT broker: {e}")
            print("   Make sure the MQTT broker is running.")
            return
        
        print(f"\n🚀 Device Simulator started with {len(self.devices)} devices")
        print("   Press Ctrl+C to stop\n")
        
        # Main loop - publish telemetry periodically
        try:
            while self.running:
                await self.publish_telemetry()
                await self.simulate_events()
                await asyncio.sleep(5)  # Publish every 5 seconds
                
        except KeyboardInterrupt:
            print("\n⏹️  Stopping simulator...")
        finally:
            self.stop()
    
    async def publish_telemetry(self):
        """Publish telemetry data for all devices."""
        for device_id, device in self.devices.items():
            if device.is_online:
                telemetry = device.get_telemetry()
                self.client.publish(device.telemetry_topic, json.dumps(telemetry))
        
        # Count active devices
        on_count = sum(1 for d in self.devices.values() if d.is_on)
        total_power = sum(d.get_current_power() for d in self.devices.values())
        print(f"📊 Telemetry: {on_count}/{len(self.devices)} devices on, {total_power:.1f}W total power")
    
    async def simulate_events(self):
        """Simulate random events (motion detection, etc.)."""
        # Simulate motion detection
        for device in self.devices.values():
            if device.device_type == "sensor":
                # Random motion detection
                if random.random() < 0.1:  # 10% chance
                    device.motion_detected = True
                    print(f"🚶 Motion detected in {device.room}")
                    
                    # Motion alert topic
                    alert = {
                        "device_id": device.device_id,
                        "event": "motion_detected",
                        "room": device.room,
                        "timestamp": datetime.utcnow().isoformat()
                    }
                    self.client.publish(
                        f"smarthome/{self.home_id}/alerts",
                        json.dumps(alert)
                    )
                    
                    # Clear motion after a few seconds
                    await asyncio.sleep(2)
                    device.motion_detected = False
        
        # Simulate random device state changes (like manual switches)
        if random.random() < 0.02:  # 2% chance
            device = random.choice(list(self.devices.values()))
            if device.device_type in ["light", "plug", "fan"]:
                device.is_on = not device.is_on
                print(f"🔄 Manual toggle: {device.device_id} is now {'ON' if device.is_on else 'OFF'}")
                self.client.publish(device.state_topic, json.dumps(device.get_state()))
        
        # Simulate occasional device going offline/online
        if random.random() < 0.005:  # 0.5% chance
            device = random.choice(list(self.devices.values()))
            device.is_online = not device.is_online
            status = "ONLINE" if device.is_online else "OFFLINE"
            print(f"{'🟢' if device.is_online else '🔴'} Device {device.device_id} is now {status}")
            self.client.publish(device.state_topic, json.dumps(device.get_state()))
    
    def stop(self):
        """Stop the simulator."""
        self.running = False
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
        print("✅ Simulator stopped")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="IoT Device Simulator")
    parser.add_argument(
        "--broker-host",
        default=DEFAULT_BROKER_HOST,
        help=f"MQTT broker host (default: {DEFAULT_BROKER_HOST})"
    )
    parser.add_argument(
        "--broker-port",
        type=int,
        default=DEFAULT_BROKER_PORT,
        help=f"MQTT broker port (default: {DEFAULT_BROKER_PORT})"
    )
    parser.add_argument(
        "--home-id",
        default=HOME_ID,
        help=f"Home ID for MQTT topics (default: {HOME_ID})"
    )
    
    args = parser.parse_args()
    
    print("🏠 AIoT Smart Home - Device Simulator")
    print("=" * 50)
    
    simulator = DeviceSimulator(
        broker_host=args.broker_host,
        broker_port=args.broker_port,
        home_id=args.home_id
    )
    
    # Create default devices
    simulator.create_default_devices()
    
    # Run simulator
    asyncio.run(simulator.start())


if __name__ == "__main__":
    main()
