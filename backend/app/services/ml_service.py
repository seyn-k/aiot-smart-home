"""
AI/ML service for pattern learning and prediction.
"""
import numpy as np
from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta
from uuid import UUID
import structlog

from app.config import settings

logger = structlog.get_logger(__name__)


class FeatureExtractor:
    """Extract features from device usage data for ML models."""
    
    def extract_temporal_features(self, dt: datetime) -> Dict[str, Any]:
        """Extract time-based features."""
        return {
            "hour_of_day": dt.hour,
            "day_of_week": dt.weekday(),
            "is_weekend": dt.weekday() >= 5,
            "minutes_since_midnight": dt.hour * 60 + dt.minute,
            "is_morning": 6 <= dt.hour < 12,
            "is_afternoon": 12 <= dt.hour < 18,
            "is_evening": 18 <= dt.hour < 22,
            "is_night": dt.hour >= 22 or dt.hour < 6
        }
    
    def extract_usage_features(
        self, 
        usage_history: List[Dict],
        current_hour: int,
        current_day: int
    ) -> Dict[str, Any]:
        """Extract usage pattern features from historical data."""
        if not usage_history:
            return {
                "avg_usage_this_hour": 0.5,
                "usage_probability": 0.5,
                "avg_on_duration_minutes": 60
            }
        
        # Filter for same hour/day patterns
        same_time = [u for u in usage_history 
                     if u.get("hour") == current_hour 
                     and u.get("day_of_week") == current_day]
        
        if same_time:
            on_count = sum(1 for u in same_time if u.get("is_on"))
            probability = on_count / len(same_time)
        else:
            probability = 0.5
        
        return {
            "avg_usage_this_hour": probability,
            "usage_probability": probability,
            "avg_on_duration_minutes": 60  # Simplified
        }


class UsagePatternModel:
    """
    Simple usage pattern prediction model.
    Uses statistical patterns for prediction (can be enhanced with LSTM/RF).
    """
    
    def __init__(self):
        self.feature_extractor = FeatureExtractor()
        self.patterns: Dict[str, Dict] = {}  # device_id -> patterns
    
    def update_patterns(
        self, 
        device_id: str, 
        usage_data: List[Dict]
    ):
        """Update learned patterns for a device."""
        if not usage_data:
            return
        
        # Build hourly/daily pattern matrix
        pattern_matrix = {}
        
        for entry in usage_data:
            time = entry.get("time")
            if isinstance(time, str):
                time = datetime.fromisoformat(time)
            
            key = (time.weekday(), time.hour)
            if key not in pattern_matrix:
                pattern_matrix[key] = {"on_count": 0, "total": 0, "power_sum": 0}
            
            pattern_matrix[key]["total"] += 1
            if entry.get("is_on"):
                pattern_matrix[key]["on_count"] += 1
                pattern_matrix[key]["power_sum"] += entry.get("power_watts", 0)
        
        # Calculate probabilities
        patterns = {}
        for (day, hour), stats in pattern_matrix.items():
            prob = stats["on_count"] / stats["total"] if stats["total"] > 0 else 0.5
            avg_power = stats["power_sum"] / stats["on_count"] if stats["on_count"] > 0 else 0
            
            patterns[f"{day}_{hour}"] = {
                "probability": prob,
                "avg_power": avg_power,
                "sample_count": stats["total"]
            }
        
        self.patterns[device_id] = patterns
        logger.info("Patterns updated", device_id=device_id, pattern_count=len(patterns))
    
    def predict(
        self, 
        device_id: str, 
        target_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Predict device state for the target time.
        
        Returns prediction with confidence score.
        """
        if target_time is None:
            target_time = datetime.utcnow()
        
        # Get temporal features
        temporal = self.feature_extractor.extract_temporal_features(target_time)
        
        # Look up pattern
        key = f"{temporal['day_of_week']}_{temporal['hour_of_day']}"
        device_patterns = self.patterns.get(device_id, {})
        pattern = device_patterns.get(key)
        
        if pattern:
            probability = pattern["probability"]
            confidence = min(pattern["sample_count"] / 100, 1.0)  # More samples = higher confidence
        else:
            probability = 0.5
            confidence = 0.1
        
        should_be_on = probability > 0.5
        
        return {
            "device_id": device_id,
            "should_be_on": should_be_on,
            "probability": probability,
            "confidence": confidence,
            "predicted_for": target_time.isoformat(),
            "contributing_factors": {
                "hour_of_day": temporal["hour_of_day"],
                "day_of_week": temporal["day_of_week"],
                "is_weekend": temporal["is_weekend"],
                "historical_probability": probability
            }
        }


class AutomationDecisionEngine:
    """
    Makes automation decisions based on AI predictions.
    """
    
    def __init__(self, confidence_threshold: float = None):
        self.model = UsagePatternModel()
        self.confidence_threshold = confidence_threshold or settings.prediction_confidence_threshold
    
    async def evaluate_device(
        self, 
        device_id: str, 
        current_state: bool
    ) -> Optional[Dict[str, Any]]:
        """
        Evaluate if a device should be automated.
        
        Returns action if automation should occur, None otherwise.
        """
        prediction = self.model.predict(device_id)
        predicted_state = prediction["should_be_on"]
        confidence = prediction["confidence"]
        
        # No action if states match
        if current_state == predicted_state:
            return None
        
        # No action if confidence is too low
        if confidence < self.confidence_threshold:
            logger.debug(
                "Low confidence prediction skipped",
                device_id=device_id,
                confidence=confidence,
                threshold=self.confidence_threshold
            )
            return None
        
        action = "turn_on" if predicted_state else "turn_off"
        
        return {
            "device_id": device_id,
            "action": action,
            "source": "ai_prediction",
            "confidence": confidence,
            "reasoning": prediction["contributing_factors"]
        }


# Global instances
pattern_model = UsagePatternModel()
automation_engine = AutomationDecisionEngine()
