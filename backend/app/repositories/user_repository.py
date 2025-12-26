"""
User repository for database operations.
"""
from typing import Optional, List
from uuid import UUID
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user import User, Home, UserSession, HomeMembership
from app.core.security import hash_password


class UserRepository:
    """Repository for User-related database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(
        self,
        email: str,
        password: str,
        full_name: Optional[str] = None,
        phone: Optional[str] = None,
        timezone: str = "UTC"
    ) -> User:
        """Create a new user."""
        user = User(
            email=email.lower(),
            password_hash=hash_password(password),
            full_name=full_name,
            phone=phone,
            timezone=timezone
        )
        self.db.add(user)
        await self.db.flush()
        return user
    
    async def get_by_id(self, user_id: str | UUID) -> Optional[User]:
        """Get user by ID."""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email address."""
        result = await self.db.execute(
            select(User).where(User.email == email.lower())
        )
        return result.scalar_one_or_none()
    
    async def update(
        self, 
        user_id: str | UUID, 
        **kwargs
    ) -> Optional[User]:
        """Update user attributes."""
        # Filter out None values
        update_data = {k: v for k, v in kwargs.items() if v is not None}
        
        if not update_data:
            return await self.get_by_id(user_id)
        
        await self.db.execute(
            update(User).where(User.id == user_id).values(**update_data)
        )
        await self.db.flush()
        return await self.get_by_id(user_id)
    
    async def delete(self, user_id: str | UUID) -> bool:
        """Delete a user."""
        result = await self.db.execute(
            delete(User).where(User.id == user_id)
        )
        return result.rowcount > 0
    
    async def verify_email(self, user_id: str | UUID) -> bool:
        """Mark user's email as verified."""
        result = await self.db.execute(
            update(User).where(User.id == user_id).values(is_verified=True)
        )
        return result.rowcount > 0


class HomeRepository:
    """Repository for Home-related database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(
        self,
        user_id: str | UUID,
        name: str,
        address: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        timezone: Optional[str] = None
    ) -> Home:
        """Create a new home."""
        home = Home(
            user_id=user_id,
            name=name,
            address=address,
            latitude=latitude,
            longitude=longitude,
            timezone=timezone
        )
        self.db.add(home)
        await self.db.flush()
        
        # Create owner membership
        membership = HomeMembership(
            user_id=user_id,
            home_id=home.id,
            role="owner"
        )
        self.db.add(membership)
        await self.db.flush()
        
        return home
    
    async def get_by_id(self, home_id: str | UUID) -> Optional[Home]:
        """Get home by ID."""
        result = await self.db.execute(
            select(Home).where(Home.id == home_id)
        )
        return result.scalar_one_or_none()
    
    async def get_user_homes(self, user_id: str | UUID) -> List[Home]:
        """Get all homes for a user (owned or member of)."""
        result = await self.db.execute(
            select(Home)
            .join(HomeMembership)
            .where(HomeMembership.user_id == user_id)
            .options(selectinload(Home.devices))
        )
        return list(result.scalars().all())
    
    async def get_home_with_devices(self, home_id: str | UUID) -> Optional[Home]:
        """Get home with all devices loaded."""
        result = await self.db.execute(
            select(Home)
            .where(Home.id == home_id)
            .options(selectinload(Home.devices))
        )
        return result.scalar_one_or_none()
    
    async def update(self, home_id: str | UUID, **kwargs) -> Optional[Home]:
        """Update home attributes."""
        update_data = {k: v for k, v in kwargs.items() if v is not None}
        
        if not update_data:
            return await self.get_by_id(home_id)
        
        await self.db.execute(
            update(Home).where(Home.id == home_id).values(**update_data)
        )
        await self.db.flush()
        return await self.get_by_id(home_id)
    
    async def delete(self, home_id: str | UUID) -> bool:
        """Delete a home."""
        result = await self.db.execute(
            delete(Home).where(Home.id == home_id)
        )
        return result.rowcount > 0
    
    async def add_member(
        self,
        home_id: str | UUID,
        user_id: str | UUID,
        role: str = "member"
    ) -> HomeMembership:
        """Add a member to a home."""
        membership = HomeMembership(
            home_id=home_id,
            user_id=user_id,
            role=role
        )
        self.db.add(membership)
        await self.db.flush()
        return membership
    
    async def get_user_role(
        self, 
        home_id: str | UUID, 
        user_id: str | UUID
    ) -> Optional[str]:
        """Get user's role in a home."""
        result = await self.db.execute(
            select(HomeMembership.role)
            .where(
                HomeMembership.home_id == home_id,
                HomeMembership.user_id == user_id
            )
        )
        return result.scalar_one_or_none()
