"""
Home management endpoints.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.repositories.user_repository import HomeRepository
from app.schemas.user import HomeCreate, HomeUpdate, HomeResponse
from app.schemas.common import APIResponse
from app.models.user import User

router = APIRouter()


@router.get("", response_model=APIResponse[List[HomeResponse]])
async def list_homes(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all homes the user has access to.
    """
    home_repo = HomeRepository(db)
    homes = await home_repo.get_user_homes(current_user.id)
    
    return APIResponse(
        data=[
            HomeResponse(
                **home.__dict__,
                device_count=len(home.devices) if home.devices else 0
            )
            for home in homes
        ]
    )


@router.post("", response_model=APIResponse[HomeResponse], status_code=201)
async def create_home(
    home_data: HomeCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new home.
    """
    home_repo = HomeRepository(db)
    
    home = await home_repo.create(
        user_id=current_user.id,
        name=home_data.name,
        address=home_data.address,
        latitude=home_data.latitude,
        longitude=home_data.longitude,
        timezone=home_data.timezone
    )
    
    return APIResponse(
        data=HomeResponse.model_validate(home),
        message="Home created successfully"
    )


@router.get("/{home_id}", response_model=APIResponse[HomeResponse])
async def get_home(
    home_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get home details by ID.
    """
    home_repo = HomeRepository(db)
    
    # Check access
    role = await home_repo.get_user_role(home_id, current_user.id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home not found"
        )
    
    home = await home_repo.get_home_with_devices(home_id)
    
    return APIResponse(
        data=HomeResponse(
            **home.__dict__,
            device_count=len(home.devices) if home.devices else 0
        )
    )


@router.patch("/{home_id}", response_model=APIResponse[HomeResponse])
async def update_home(
    home_id: UUID,
    update_data: HomeUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update home details.
    """
    home_repo = HomeRepository(db)
    
    # Check access (must be owner or admin)
    role = await home_repo.get_user_role(home_id, current_user.id)
    if role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    home = await home_repo.update(
        home_id,
        name=update_data.name,
        address=update_data.address,
        latitude=update_data.latitude,
        longitude=update_data.longitude,
        timezone=update_data.timezone,
        settings=update_data.settings
    )
    
    return APIResponse(
        data=HomeResponse.model_validate(home),
        message="Home updated successfully"
    )


@router.delete("/{home_id}")
async def delete_home(
    home_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a home and all associated data.
    """
    home_repo = HomeRepository(db)
    
    # Check access (must be owner)
    role = await home_repo.get_user_role(home_id, current_user.id)
    if role != "owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner can delete a home"
        )
    
    await home_repo.delete(home_id)
    
    return APIResponse(message="Home deleted successfully")


@router.post("/{home_id}/members")
async def invite_member(
    home_id: UUID,
    email: str,
    role: str = "member",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Invite a user to join a home.
    """
    home_repo = HomeRepository(db)
    
    # Check access (must be owner or admin)
    user_role = await home_repo.get_user_role(home_id, current_user.id)
    if user_role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # TODO: Send invitation email and create pending membership
    
    return APIResponse(message="Invitation sent successfully")
