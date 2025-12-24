"""
Automation repository for database operations.
"""
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.automation import (
    AutomationRule, AutomationLog, TriggerType, ActionType
)


class AutomationRepository:
    """Repository for Automation-related database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_rule(
        self,
        home_id: str | UUID,
        name: str,
        trigger_type: TriggerType,
        trigger_config: dict,
        action_type: ActionType,
        action_config: dict,
        target_device_ids: List[str],
        description: Optional[str] = None,
        priority: int = 0
    ) -> AutomationRule:
        """Create a new automation rule."""
        rule = AutomationRule(
            home_id=home_id,
            name=name,
            description=description,
            trigger_type=trigger_type,
            trigger_config=trigger_config,
            action_type=action_type,
            action_config=action_config,
            target_device_ids=target_device_ids,
            priority=priority
        )
        self.db.add(rule)
        await self.db.flush()
        return rule
    
    async def get_rule_by_id(
        self, 
        rule_id: str | UUID
    ) -> Optional[AutomationRule]:
        """Get automation rule by ID."""
        result = await self.db.execute(
            select(AutomationRule).where(AutomationRule.id == rule_id)
        )
        return result.scalar_one_or_none()
    
    async def get_home_rules(
        self,
        home_id: str | UUID,
        enabled_only: bool = False,
        trigger_type: Optional[TriggerType] = None
    ) -> List[AutomationRule]:
        """Get all automation rules for a home."""
        query = select(AutomationRule).where(
            AutomationRule.home_id == home_id
        )
        
        if enabled_only:
            query = query.where(AutomationRule.is_enabled == True)
        if trigger_type:
            query = query.where(AutomationRule.trigger_type == trigger_type)
        
        query = query.order_by(AutomationRule.priority.desc())
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_ai_rules(
        self,
        home_id: str | UUID
    ) -> List[AutomationRule]:
        """Get AI prediction-based automation rules for a home."""
        return await self.get_home_rules(
            home_id=home_id,
            enabled_only=True,
            trigger_type=TriggerType.AI_PREDICTION
        )
    
    async def update_rule(
        self,
        rule_id: str | UUID,
        **kwargs
    ) -> Optional[AutomationRule]:
        """Update automation rule attributes."""
        update_data = {k: v for k, v in kwargs.items() if v is not None}
        
        if not update_data:
            return await self.get_rule_by_id(rule_id)
        
        await self.db.execute(
            update(AutomationRule)
            .where(AutomationRule.id == rule_id)
            .values(**update_data)
        )
        await self.db.flush()
        return await self.get_rule_by_id(rule_id)
    
    async def toggle_rule(
        self,
        rule_id: str | UUID,
        enabled: bool
    ) -> bool:
        """Enable or disable an automation rule."""
        result = await self.db.execute(
            update(AutomationRule)
            .where(AutomationRule.id == rule_id)
            .values(is_enabled=enabled)
        )
        await self.db.flush()
        return result.rowcount > 0
    
    async def delete_rule(self, rule_id: str | UUID) -> bool:
        """Delete an automation rule."""
        result = await self.db.execute(
            delete(AutomationRule).where(AutomationRule.id == rule_id)
        )
        return result.rowcount > 0
    
    # Automation Logs
    async def create_log(
        self,
        action_type: ActionType,
        was_successful: bool,
        rule_id: Optional[str | UUID] = None,
        device_id: Optional[str | UUID] = None,
        trigger_reason: Optional[str] = None,
        error_message: Optional[str] = None
    ) -> AutomationLog:
        """Create an automation execution log."""
        log = AutomationLog(
            rule_id=rule_id,
            device_id=device_id,
            action_type=action_type,
            trigger_reason=trigger_reason,
            was_successful=was_successful,
            error_message=error_message
        )
        self.db.add(log)
        await self.db.flush()
        return log
    
    async def get_logs(
        self,
        home_id: Optional[str | UUID] = None,
        rule_id: Optional[str | UUID] = None,
        device_id: Optional[str | UUID] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[AutomationLog]:
        """Get automation logs with optional filters."""
        query = select(AutomationLog)
        
        if rule_id:
            query = query.where(AutomationLog.rule_id == rule_id)
        if device_id:
            query = query.where(AutomationLog.device_id == device_id)
        
        query = query.order_by(AutomationLog.executed_at.desc())
        query = query.offset(offset).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_recent_executions_count(
        self,
        rule_id: str | UUID,
        hours: int = 24
    ) -> int:
        """Count rule executions in the last N hours."""
        from sqlalchemy import func
        
        since = datetime.utcnow() - datetime.timedelta(hours=hours)
        
        result = await self.db.execute(
            select(func.count(AutomationLog.id))
            .where(
                AutomationLog.rule_id == rule_id,
                AutomationLog.executed_at >= since
            )
        )
        return result.scalar() or 0
