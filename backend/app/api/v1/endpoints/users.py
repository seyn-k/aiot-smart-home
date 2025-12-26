"""
User management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserUpdate, UserResponse
from app.schemas.common import APIResponse
from app.models.user import User

router = APIRouter()


@router.get("/profile", response_model=APIResponse[UserResponse])
async def get_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Get current user's profile.
    """
    return APIResponse(data=UserResponse.model_validate(current_user))


@router.patch("/profile", response_model=APIResponse[UserResponse])
async def update_profile(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update current user's profile.
    """
    user_repo = UserRepository(db)
    
    updated_user = await user_repo.update(
        current_user.id,
        full_name=update_data.full_name,
        phone=update_data.phone,
        timezone=update_data.timezone,
        notification_preferences=update_data.notification_preferences
    )
    
    return APIResponse(
        data=UserResponse.model_validate(updated_user),
        message="Profile updated successfully"
    )


@router.delete("/account")
async def delete_account(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete user's account and all associated data.
    """
    user_repo = UserRepository(db)
    
    # This will cascade delete homes, devices, etc.
    await user_repo.delete(current_user.id)
    
    return APIResponse(message="Account deleted successfully")


@router.post("/verify-email/{token}")
async def verify_email(
    token: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Verify user's email with token.
    """
    # TODO: Implement email verification token validation
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Email verification not implemented"
    )
