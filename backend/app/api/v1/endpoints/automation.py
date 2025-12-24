"""
Automation rules endpoints.
"""
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.repositories.user_repository import HomeRepository
from app.repositories.automation_repository import AutomationRepository
from app.models.user import User
from app.models.automation import TriggerType
from app.schemas.automation import (
    AutomationRuleCreate, AutomationRuleUpdate, AutomationRuleResponse,
    AutomationLogResponse
)
from app.schemas.common import APIResponse

router = APIRouter()


@router.get("/rules", response_model=APIResponse[List[AutomationRuleResponse]])
async def list_rules(
    home_id: Optional[UUID] = Query(None),
    enabled_only: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all automation rules."""
    home_repo = HomeRepository(db)
    auto_repo = AutomationRepository(db)
    
    homes = await home_repo.get_user_homes(current_user.id)
    home_ids = [h.id for h in homes]
    
    if home_id and home_id in home_ids:
        home_ids = [home_id]
    
    all_rules = []
    for hid in home_ids:
        rules = await auto_repo.get_home_rules(hid, enabled_only=enabled_only)
        all_rules.extend(rules)
    
    return APIResponse(data=[AutomationRuleResponse.model_validate(r) for r in all_rules])


@router.post("/rules", response_model=APIResponse[AutomationRuleResponse], status_code=201)
async def create_rule(
    rule_data: AutomationRuleCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new automation rule."""
    home_repo = HomeRepository(db)
    auto_repo = AutomationRepository(db)
    
    role = await home_repo.get_user_role(rule_data.home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    rule = await auto_repo.create_rule(
        home_id=rule_data.home_id,
        name=rule_data.name,
        description=rule_data.description,
        trigger_type=rule_data.trigger_type,
        trigger_config=rule_data.trigger_config,
        action_type=rule_data.action_type,
        action_config=rule_data.action_config,
        target_device_ids=[str(d) for d in rule_data.target_device_ids],
        priority=rule_data.priority
    )
    
    return APIResponse(data=AutomationRuleResponse.model_validate(rule))


@router.patch("/rules/{rule_id}", response_model=APIResponse[AutomationRuleResponse])
async def update_rule(
    rule_id: UUID,
    update_data: AutomationRuleUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update an automation rule."""
    home_repo = HomeRepository(db)
    auto_repo = AutomationRepository(db)
    
    rule = await auto_repo.get_rule_by_id(rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    
    role = await home_repo.get_user_role(rule.home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    updated = await auto_repo.update_rule(rule_id, **update_data.model_dump(exclude_none=True))
    return APIResponse(data=AutomationRuleResponse.model_validate(updated))


@router.delete("/rules/{rule_id}")
async def delete_rule(
    rule_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete an automation rule."""
    auto_repo = AutomationRepository(db)
    await auto_repo.delete_rule(rule_id)
    return APIResponse(message="Rule deleted")


@router.get("/logs", response_model=APIResponse[List[AutomationLogResponse]])
async def get_logs(
    limit: int = Query(100, le=1000),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get automation execution logs."""
    auto_repo = AutomationRepository(db)
    logs = await auto_repo.get_logs(limit=limit)
    return APIResponse(data=[AutomationLogResponse.model_validate(l) for l in logs])
