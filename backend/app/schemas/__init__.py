# Schemas module
from app.schemas.user import (
    UserCreate, UserUpdate, UserResponse, 
    HomeCreate, HomeUpdate, HomeResponse,
    TokenResponse, LoginRequest
)
from app.schemas.device import (
    DeviceCreate, DeviceUpdate, DeviceResponse, 
    DeviceControlRequest, DeviceStatusResponse
)
from app.schemas.energy import (
    EnergyLogCreate, EnergyLogResponse,
    EnergySummaryResponse, EnergyHistoryRequest
)
from app.schemas.automation import (
    AutomationRuleCreate, AutomationRuleUpdate, 
    AutomationRuleResponse, AutomationLogResponse
)
from app.schemas.common import (
    APIResponse, PaginatedResponse, ErrorResponse
)

__all__ = [
    "UserCreate", "UserUpdate", "UserResponse",
    "HomeCreate", "HomeUpdate", "HomeResponse",
    "TokenResponse", "LoginRequest",
    "DeviceCreate", "DeviceUpdate", "DeviceResponse",
    "DeviceControlRequest", "DeviceStatusResponse",
    "EnergyLogCreate", "EnergyLogResponse",
    "EnergySummaryResponse", "EnergyHistoryRequest",
    "AutomationRuleCreate", "AutomationRuleUpdate",
    "AutomationRuleResponse", "AutomationLogResponse",
    "APIResponse", "PaginatedResponse", "ErrorResponse"
]
