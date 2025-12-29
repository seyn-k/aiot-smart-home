"""
Automation Engine Service.
Handles automation rule execution, scheduling, and trigger processing.
"""
import asyncio
from typing import List, Optional
from datetime import datetime, timedelta
from uuid import UUID
import structlog

from app.config import settings
from app.services.mqtt_service import mqtt_manager
from app.services.websocket_manager import connection_manager

logger = structlog.get_logger(__name__)


class AutomationEngine:
    """
    Engine for processing and executing automation rules.
    """
    
    def __init__(self):
        self.running = False
        self._scheduler_task = None
        self._scheduled_rules = {}
    
    async def start(self):
        """Start the automation engine."""
        self.running = True
        self._scheduler_task = asyncio.create_task(self._scheduler_loop())
        logger.info("Automation engine started")
    
    async def stop(self):
        """Stop the automation engine."""
        self.running = False
        if self._scheduler_task:
            self._scheduler_task.cancel()
            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass
        logger.info("Automation engine stopped")
    
    async def _scheduler_loop(self):
        """Background task to check and execute scheduled automations."""
        while self.running:
            try:
                await self._check_scheduled_automations()
                await asyncio.sleep(60)  # Check every minute
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("Scheduler error", error=str(e))
                await asyncio.sleep(60)
    
    async def _check_scheduled_automations(self):
        """Check for automations that should run now."""
        # This would query the database for enabled rules
        # and check if their trigger conditions are met
        logger.debug("Checking scheduled automations")
        # Implementation would go here
    
    async def execute_rule(
        self,
        rule_id: UUID,
        trigger_reason: str,
        db_session
    ) -> dict:
        """
        Execute an automation rule.
        
        Args:
            rule_id: The automation rule ID
            trigger_reason: Why this rule was triggered
            db_session: Database session
            
        Returns:
            Execution result dict
        """
        from app.repositories.automation_repository import AutomationRepository
        from app.repositories.device_repository import DeviceRepository
        from app.repositories.activity_log_repository import ActivityLogRepository
        from app.models.activity_log import LogType, LogCategory
        
        auto_repo = AutomationRepository(db_session)
        device_repo = DeviceRepository(db_session)
        log_repo = ActivityLogRepository(db_session)
        
        rule = await auto_repo.get_rule_by_id(rule_id)
        if not rule or not rule.is_enabled:
            return {"success": False, "error": "Rule not found or disabled"}
        
        result = {
            "rule_id": str(rule_id),
            "rule_name": rule.name,
            "trigger_reason": trigger_reason,
            "executed_actions": [],
            "errors": [],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Get target devices
        target_device_ids = rule.target_device_ids or []
        
        for device_id_str in target_device_ids:
            try:
                device_id = UUID(device_id_str)
                device = await device_repo.get_by_id(device_id)
                
                if not device:
                    result["errors"].append(f"Device {device_id_str} not found")
                    continue
                
                # Determine action
                action = rule.action_type
                if action in ["turn_on", "turn_off", "toggle"]:
                    import uuid as uuid_lib
                    message_id = str(uuid_lib.uuid4())
                    
                    success = await mqtt_manager.send_device_command(
                        device_id=device_id_str,
                        mqtt_topic=device.mqtt_command_topic,
                        action=action,
                        message_id=message_id,
                        source="automation",
                        params=rule.action_config
                    )
                    
                    if success:
                        result["executed_actions"].append({
                            "device_id": device_id_str,
                            "device_name": device.name,
                            "action": action,
                            "status": "sent"
                        })
                    else:
                        result["errors"].append(f"Failed to send command to {device.name}")
                        
            except Exception as e:
                result["errors"].append(f"Error executing on {device_id_str}: {str(e)}")
        
        # Log the execution
        success = len(result["errors"]) == 0
        await log_repo.create(
            home_id=rule.home_id,
            message=f"Automation '{rule.name}' executed: {trigger_reason}",
            log_type=LogType.SUCCESS if success else LogType.WARNING,
            category=LogCategory.AUTOMATION,
            details=result,
            automation_id=rule_id
        )
        
        # Record execution in automation log
        await auto_repo.log_execution(
            rule_id=rule_id,
            status="success" if success else "partial",
            trigger_reason=trigger_reason,
            actions_executed=result["executed_actions"],
            error_message="; ".join(result["errors"]) if result["errors"] else None
        )
        
        # Notify connected clients
        # (would use websocket manager here)
        
        result["success"] = success
        return result
    
    async def check_sensor_trigger(
        self,
        device_id: UUID,
        sensor_data: dict,
        db_session
    ):
        """Check if sensor data triggers any automation rules."""
        from app.repositories.automation_repository import AutomationRepository
        
        auto_repo = AutomationRepository(db_session)
        
        # Find rules with sensor triggers for this device's home
        # This would be implemented based on your specific sensor trigger logic
        logger.debug("Checking sensor triggers", device_id=str(device_id))
    
    async def check_time_triggers(self, db_session):
        """Check for time-based triggers that should execute now."""
        from app.repositories.automation_repository import AutomationRepository
        
        auto_repo = AutomationRepository(db_session)
        now = datetime.utcnow()
        
        # Get all enabled rules with schedule triggers
        # Check if current time matches the schedule
        # Execute matching rules
        logger.debug("Checking time triggers", time=now.isoformat())


# Global automation engine instance
automation_engine = AutomationEngine()
