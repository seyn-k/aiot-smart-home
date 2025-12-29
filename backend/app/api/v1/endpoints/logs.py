"""
Activity Log endpoints.
"""
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.repositories.user_repository import HomeRepository
from app.repositories.activity_log_repository import ActivityLogRepository
from app.models.user import User
from app.schemas.activity_log import (
    ActivityLogResponse, ActivityLogListResponse, UnreadCountResponse
)
from app.schemas.common import APIResponse

router = APIRouter()


@router.get("", response_model=APIResponse[ActivityLogListResponse])
async def list_logs(
    home_id: UUID = Query(...),
    log_type: Optional[str] = Query(None, pattern="^(info|warning|success|error)$"),
    category: Optional[str] = Query(None),
    unread_only: bool = Query(False),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get activity logs with pagination and filtering."""
    home_repo = HomeRepository(db)
    log_repo = ActivityLogRepository(db)
    
    # Check access
    role = await home_repo.get_user_role(home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home not found"
        )
    
    offset = (page - 1) * page_size
    
    logs = await log_repo.get_home_logs(
        home_id=home_id,
        log_type=log_type,
        category=category,
        unread_only=unread_only,
        limit=page_size,
        offset=offset
    )
    
    total = await log_repo.get_total_count(
        home_id=home_id,
        log_type=log_type,
        category=category,
        unread_only=unread_only
    )
    
    unread_data = await log_repo.get_unread_count(home_id)
    
    return APIResponse(
        data=ActivityLogListResponse(
            logs=[ActivityLogResponse.model_validate(l) for l in logs],
            total=total,
            unread_count=unread_data["total"],
            page=page,
            page_size=page_size
        )
    )


@router.get("/unread", response_model=APIResponse[UnreadCountResponse])
async def get_unread_count(
    home_id: UUID = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get unread logs count by category."""
    home_repo = HomeRepository(db)
    log_repo = ActivityLogRepository(db)
    
    # Check access
    role = await home_repo.get_user_role(home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home not found"
        )
    
    unread_data = await log_repo.get_unread_count(home_id)
    
    return APIResponse(
        data=UnreadCountResponse(
            unread_count=unread_data["total"],
            by_category=unread_data["by_category"]
        )
    )


@router.put("/{log_id}/read", response_model=APIResponse[ActivityLogResponse])
async def mark_log_as_read(
    log_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark a log as read."""
    home_repo = HomeRepository(db)
    log_repo = ActivityLogRepository(db)
    
    log = await log_repo.get_by_id(log_id)
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Log not found"
        )
    
    # Check access
    role = await home_repo.get_user_role(log.home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Log not found"
        )
    
    updated = await log_repo.mark_as_read(log_id)
    
    return APIResponse(data=ActivityLogResponse.model_validate(updated))


@router.put("/read-all")
async def mark_all_logs_as_read(
    home_id: UUID = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark all logs as read for a home."""
    home_repo = HomeRepository(db)
    log_repo = ActivityLogRepository(db)
    
    # Check access
    role = await home_repo.get_user_role(home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home not found"
        )
    
    count = await log_repo.mark_all_as_read(home_id)
    
    return APIResponse(message=f"Marked {count} logs as read")


@router.delete("/{log_id}")
async def delete_log(
    log_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a log entry."""
    home_repo = HomeRepository(db)
    log_repo = ActivityLogRepository(db)
    
    log = await log_repo.get_by_id(log_id)
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Log not found"
        )
    
    # Check access (only owner and admin can delete logs)
    role = await home_repo.get_user_role(log.home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    await log_repo.delete(log_id)
    
    return APIResponse(message="Log deleted successfully")
