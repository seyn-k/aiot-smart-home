"""
Activity Log repository for database operations.
"""
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime

from sqlalchemy import select, func, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity_log import ActivityLog, LogType, LogCategory


class ActivityLogRepository:
    """Repository for ActivityLog database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(
        self,
        home_id: UUID,
        message: str,
        log_type: str = LogType.INFO,
        category: str = LogCategory.SYSTEM,
        details: Dict[str, Any] = None,
        device_id: Optional[UUID] = None,
        automation_id: Optional[UUID] = None,
        user_id: Optional[UUID] = None
    ) -> ActivityLog:
        """Create a new activity log entry."""
        log = ActivityLog(
            home_id=home_id,
            log_type=log_type,
            category=category,
            message=message,
            details=details or {},
            device_id=device_id,
            automation_id=automation_id,
            user_id=user_id
        )
        
        self.db.add(log)
        await self.db.commit()
        await self.db.refresh(log)
        
        return log
    
    async def get_by_id(self, log_id: UUID) -> Optional[ActivityLog]:
        """Get log by ID."""
        result = await self.db.execute(
            select(ActivityLog).where(ActivityLog.id == log_id)
        )
        return result.scalar_one_or_none()
    
    async def get_home_logs(
        self,
        home_id: UUID,
        log_type: Optional[str] = None,
        category: Optional[str] = None,
        unread_only: bool = False,
        limit: int = 50,
        offset: int = 0
    ) -> List[ActivityLog]:
        """Get activity logs for a home with filtering."""
        query = select(ActivityLog).where(ActivityLog.home_id == home_id)
        
        if log_type:
            query = query.where(ActivityLog.log_type == log_type)
        
        if category:
            query = query.where(ActivityLog.category == category)
        
        if unread_only:
            query = query.where(ActivityLog.is_read == False)
        
        query = query.order_by(desc(ActivityLog.created_at))
        query = query.offset(offset).limit(limit)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def get_total_count(
        self,
        home_id: UUID,
        log_type: Optional[str] = None,
        category: Optional[str] = None,
        unread_only: bool = False
    ) -> int:
        """Get total count of logs matching criteria."""
        query = select(func.count(ActivityLog.id)).where(
            ActivityLog.home_id == home_id
        )
        
        if log_type:
            query = query.where(ActivityLog.log_type == log_type)
        
        if category:
            query = query.where(ActivityLog.category == category)
        
        if unread_only:
            query = query.where(ActivityLog.is_read == False)
        
        result = await self.db.execute(query)
        return result.scalar() or 0
    
    async def get_unread_count(self, home_id: UUID) -> Dict[str, int]:
        """Get unread count total and by category."""
        # Total unread
        total_result = await self.db.execute(
            select(func.count(ActivityLog.id))
            .where(
                and_(
                    ActivityLog.home_id == home_id,
                    ActivityLog.is_read == False
                )
            )
        )
        total = total_result.scalar() or 0
        
        # By category
        by_category_result = await self.db.execute(
            select(ActivityLog.category, func.count(ActivityLog.id))
            .where(
                and_(
                    ActivityLog.home_id == home_id,
                    ActivityLog.is_read == False
                )
            )
            .group_by(ActivityLog.category)
        )
        by_category = {row[0]: row[1] for row in by_category_result.all()}
        
        return {
            "total": total,
            "by_category": by_category
        }
    
    async def mark_as_read(self, log_id: UUID) -> Optional[ActivityLog]:
        """Mark a log as read."""
        log = await self.get_by_id(log_id)
        if not log:
            return None
        
        log.is_read = True
        await self.db.commit()
        await self.db.refresh(log)
        
        return log
    
    async def mark_all_as_read(self, home_id: UUID) -> int:
        """Mark all logs as read for a home. Returns count of updated logs."""
        result = await self.db.execute(
            select(ActivityLog)
            .where(
                and_(
                    ActivityLog.home_id == home_id,
                    ActivityLog.is_read == False
                )
            )
        )
        logs = result.scalars().all()
        
        count = 0
        for log in logs:
            log.is_read = True
            count += 1
        
        await self.db.commit()
        return count
    
    async def delete(self, log_id: UUID) -> bool:
        """Delete a log entry."""
        log = await self.get_by_id(log_id)
        if not log:
            return False
        
        await self.db.delete(log)
        await self.db.commit()
        return True
    
    async def delete_old_logs(
        self,
        home_id: UUID,
        older_than: datetime
    ) -> int:
        """Delete logs older than a certain date. Returns count of deleted logs."""
        result = await self.db.execute(
            select(ActivityLog)
            .where(
                and_(
                    ActivityLog.home_id == home_id,
                    ActivityLog.created_at < older_than
                )
            )
        )
        logs = result.scalars().all()
        
        count = 0
        for log in logs:
            await self.db.delete(log)
            count += 1
        
        await self.db.commit()
        return count
