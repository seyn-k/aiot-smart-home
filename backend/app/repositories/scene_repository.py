"""
Scene repository for database operations.
"""
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.scene import Scene


class SceneRepository:
    """Repository for Scene database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(
        self,
        home_id: UUID,
        name: str,
        created_by: UUID,
        description: Optional[str] = None,
        icon: Optional[str] = None,
        actions: List[Dict[str, Any]] = None,
        is_favorite: bool = False
    ) -> Scene:
        """Create a new scene."""
        scene = Scene(
            home_id=home_id,
            name=name,
            description=description,
            icon=icon,
            actions=actions or [],
            is_favorite=is_favorite,
            created_by=created_by
        )
        
        self.db.add(scene)
        await self.db.commit()
        await self.db.refresh(scene)
        
        return scene
    
    async def get_by_id(self, scene_id: UUID) -> Optional[Scene]:
        """Get scene by ID."""
        result = await self.db.execute(
            select(Scene).where(Scene.id == scene_id)
        )
        return result.scalar_one_or_none()
    
    async def get_home_scenes(
        self,
        home_id: UUID,
        favorites_only: bool = False
    ) -> List[Scene]:
        """Get all scenes for a home."""
        query = select(Scene).where(Scene.home_id == home_id)
        
        if favorites_only:
            query = query.where(Scene.is_favorite == True)
        
        query = query.order_by(Scene.is_favorite.desc(), Scene.name)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def update(
        self,
        scene_id: UUID,
        **kwargs
    ) -> Optional[Scene]:
        """Update scene fields."""
        scene = await self.get_by_id(scene_id)
        if not scene:
            return None
        
        for field, value in kwargs.items():
            if value is not None and hasattr(scene, field):
                setattr(scene, field, value)
        
        await self.db.commit()
        await self.db.refresh(scene)
        
        return scene
    
    async def update_last_activated(self, scene_id: UUID) -> Optional[Scene]:
        """Update scene's last activated timestamp."""
        scene = await self.get_by_id(scene_id)
        if not scene:
            return None
        
        scene.last_activated_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(scene)
        
        return scene
    
    async def delete(self, scene_id: UUID) -> bool:
        """Delete a scene."""
        scene = await self.get_by_id(scene_id)
        if not scene:
            return False
        
        await self.db.delete(scene)
        await self.db.commit()
        return True
