"""
Scene management endpoints.
"""
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, get_cache
from app.core.redis import RedisCache
from app.repositories.user_repository import HomeRepository
from app.repositories.scene_repository import SceneRepository
from app.repositories.device_repository import DeviceRepository
from app.repositories.activity_log_repository import ActivityLogRepository
from app.models.user import User
from app.models.activity_log import LogType, LogCategory
from app.schemas.scene import (
    SceneCreate, SceneUpdate, SceneResponse, SceneActivationResponse
)
from app.schemas.common import APIResponse
from app.services.mqtt_service import mqtt_manager

router = APIRouter()


@router.get("", response_model=APIResponse[List[SceneResponse]])
async def list_scenes(
    home_id: UUID = Query(...),
    favorites_only: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all scenes for a home."""
    home_repo = HomeRepository(db)
    scene_repo = SceneRepository(db)
    
    # Check access
    role = await home_repo.get_user_role(home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home not found"
        )
    
    scenes = await scene_repo.get_home_scenes(home_id, favorites_only)
    
    return APIResponse(data=[SceneResponse.model_validate(s) for s in scenes])


@router.post("", response_model=APIResponse[SceneResponse], status_code=201)
async def create_scene(
    scene_data: SceneCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new scene."""
    home_repo = HomeRepository(db)
    scene_repo = SceneRepository(db)
    
    # Check access
    role = await home_repo.get_user_role(scene_data.home_id, current_user.id)
    if role not in ["owner", "admin", "member"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # Convert action schemas to dicts
    actions = [
        {"device_id": str(a.device_id), "state": a.state}
        for a in scene_data.actions
    ]
    
    scene = await scene_repo.create(
        home_id=scene_data.home_id,
        name=scene_data.name,
        description=scene_data.description,
        icon=scene_data.icon,
        actions=actions,
        is_favorite=scene_data.is_favorite,
        created_by=current_user.id
    )
    
    return APIResponse(
        data=SceneResponse.model_validate(scene),
        message="Scene created successfully"
    )


@router.get("/{scene_id}", response_model=APIResponse[SceneResponse])
async def get_scene(
    scene_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get scene details."""
    home_repo = HomeRepository(db)
    scene_repo = SceneRepository(db)
    
    scene = await scene_repo.get_by_id(scene_id)
    if not scene:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scene not found"
        )
    
    # Check access
    role = await home_repo.get_user_role(scene.home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scene not found"
        )
    
    return APIResponse(data=SceneResponse.model_validate(scene))


@router.patch("/{scene_id}", response_model=APIResponse[SceneResponse])
async def update_scene(
    scene_id: UUID,
    update_data: SceneUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update scene details."""
    home_repo = HomeRepository(db)
    scene_repo = SceneRepository(db)
    
    scene = await scene_repo.get_by_id(scene_id)
    if not scene:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scene not found"
        )
    
    # Check access
    role = await home_repo.get_user_role(scene.home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # Convert action schemas if provided
    update_dict = update_data.model_dump(exclude_none=True)
    if "actions" in update_dict and update_dict["actions"]:
        update_dict["actions"] = [
            {"device_id": str(a.device_id), "state": a.state}
            for a in update_data.actions
        ]
    
    updated = await scene_repo.update(scene_id, **update_dict)
    
    return APIResponse(
        data=SceneResponse.model_validate(updated),
        message="Scene updated successfully"
    )


@router.delete("/{scene_id}")
async def delete_scene(
    scene_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a scene."""
    home_repo = HomeRepository(db)
    scene_repo = SceneRepository(db)
    
    scene = await scene_repo.get_by_id(scene_id)
    if not scene:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scene not found"
        )
    
    # Check access
    role = await home_repo.get_user_role(scene.home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    await scene_repo.delete(scene_id)
    
    return APIResponse(message="Scene deleted successfully")


@router.post("/{scene_id}/activate", response_model=APIResponse[SceneActivationResponse])
async def activate_scene(
    scene_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_cache)
):
    """Activate a scene - executes all device actions."""
    home_repo = HomeRepository(db)
    scene_repo = SceneRepository(db)
    device_repo = DeviceRepository(db)
    log_repo = ActivityLogRepository(db)
    
    scene = await scene_repo.get_by_id(scene_id)
    if not scene:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scene not found"
        )
    
    # Check access
    role = await home_repo.get_user_role(scene.home_id, current_user.id)
    if not role or role == "guest":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to activate scenes"
        )
    
    success_count = 0
    failure_count = 0
    errors = []
    
    # Execute each action
    for action in scene.actions:
        try:
            device_id = UUID(action.get("device_id"))
            state = action.get("state", {})
            
            device = await device_repo.get_by_id(device_id)
            if not device:
                errors.append({"device_id": str(device_id), "error": "Device not found"})
                failure_count += 1
                continue
            
            # Determine the action to send
            is_on = state.get("isOn", state.get("is_on"))
            if is_on is not None:
                mqtt_action = "turn_on" if is_on else "turn_off"
                
                # Send MQTT command
                import uuid as uuid_lib
                message_id = str(uuid_lib.uuid4())
                
                await mqtt_manager.send_device_command(
                    device_id=str(device_id),
                    mqtt_topic=device.mqtt_command_topic,
                    action=mqtt_action,
                    message_id=message_id,
                    source="scene"
                )
                
                # Update cached state
                await cache.set_device_state(
                    str(device_id),
                    {
                        "is_on": is_on,
                        "last_command": mqtt_action,
                        "last_command_at": datetime.utcnow().isoformat()
                    }
                )
                
                success_count += 1
            else:
                # If no on/off state, consider it a success (might be other state changes)
                success_count += 1
                
        except Exception as e:
            errors.append({"device_id": action.get("device_id", "unknown"), "error": str(e)})
            failure_count += 1
    
    # Update last activated timestamp
    await scene_repo.update_last_activated(scene_id)
    
    # Log the activation
    await log_repo.create(
        home_id=scene.home_id,
        message=f"Scene '{scene.name}' activated by {current_user.full_name or current_user.email}",
        log_type=LogType.SUCCESS if failure_count == 0 else LogType.WARNING,
        category=LogCategory.AUTOMATION,
        details={
            "scene_id": str(scene_id),
            "scene_name": scene.name,
            "devices_affected": len(scene.actions),
            "success_count": success_count,
            "failure_count": failure_count
        },
        user_id=current_user.id
    )
    
    return APIResponse(
        data=SceneActivationResponse(
            scene_id=scene_id,
            scene_name=scene.name,
            devices_affected=len(scene.actions),
            success_count=success_count,
            failure_count=failure_count,
            errors=errors,
            activated_at=datetime.utcnow()
        ),
        message="Scene activated" if failure_count == 0 else f"Scene activated with {failure_count} errors"
    )
