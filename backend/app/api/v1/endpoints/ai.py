"""
AI/ML endpoints for predictions, patterns, and insights.
"""
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.repositories.user_repository import HomeRepository
from app.models.user import User
from app.schemas.automation import (
    AIPredictionResponse, PredictionFeedback, UsagePatternResponse, 
    AIInsightsResponse, AIInsight
)
from app.schemas.common import APIResponse

router = APIRouter()


@router.get("/predictions", response_model=APIResponse[List[AIPredictionResponse]])
async def get_predictions(
    device_id: Optional[UUID] = Query(None),
    status: Optional[str] = Query(None),
    limit: int = Query(50, le=200),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get AI predictions for device actions."""
    # TODO: Implement with AI prediction service
    return APIResponse(data=[])


@router.post("/predictions/{prediction_id}/feedback")
async def submit_feedback(
    prediction_id: UUID,
    feedback: PredictionFeedback,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Submit feedback for an AI prediction."""
    # TODO: Store feedback and update model training data
    return APIResponse(message="Feedback recorded. Thank you!")


@router.get("/patterns", response_model=APIResponse[List[UsagePatternResponse]])
async def get_usage_patterns(
    device_id: Optional[UUID] = Query(None),
    home_id: Optional[UUID] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get learned usage patterns for devices."""
    # TODO: Implement with pattern learning service
    return APIResponse(data=[])


@router.get("/insights", response_model=APIResponse[AIInsightsResponse])
async def get_insights(
    home_id: Optional[UUID] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get AI-generated insights and recommendations."""
    # Sample insights (would come from ML service)
    insights = [
        AIInsight(
            type="recommendation",
            title="Optimize AC Usage",
            message="Your AC runs 2 hours longer than needed. Schedule it to turn off at 10 PM.",
            potential_savings_kwh=15.5,
            confidence=0.87,
            created_at=datetime.utcnow()
        ),
        AIInsight(
            type="anomaly",
            title="Unusual Power Spike",
            message="Living room plug showed 3x normal consumption yesterday.",
            confidence=0.92,
            created_at=datetime.utcnow()
        )
    ]
    
    return APIResponse(
        data=AIInsightsResponse(
            insights=insights,
            generated_at=datetime.utcnow()
        )
    )


@router.post("/retrain")
async def trigger_retrain(
    home_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Trigger model retraining for a home (admin only)."""
    home_repo = HomeRepository(db)
    role = await home_repo.get_user_role(home_id, current_user.id)
    
    if role != "owner":
        raise HTTPException(status_code=403, detail="Only owners can trigger retraining")
    
    # TODO: Queue retraining job
    return APIResponse(message="Model retraining queued. This may take a few hours.")
