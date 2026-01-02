"""
Application configuration using Pydantic Settings.
Loads environment variables with validation and type coercion.
"""
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "AIoT Smart Home"
    app_version: str = "1.0.0"
    debug: bool = False
    secret_key: str = Field(..., min_length=32)
    
    # Database
    database_url: str = Field(..., description="PostgreSQL connection URL")
    database_pool_size: int = 20

    @property
    def async_database_url(self) -> str:
        """Ensure database URL is asyncpg compatible."""
        if self.database_url and self.database_url.startswith("postgres://"):
            return self.database_url.replace("postgres://", "postgresql+asyncpg://", 1)
        if self.database_url and self.database_url.startswith("postgresql://"):
            return self.database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
        return self.database_url
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # MQTT Broker
    mqtt_broker_host: str = "localhost"
    mqtt_broker_port: int = 1883
    mqtt_username: str = ""
    mqtt_password: str = ""
    
    # Kafka
    kafka_bootstrap_servers: str = "localhost:9092"
    
    # JWT Settings
    jwt_secret_key: str = Field(..., min_length=32)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7
    
    # AI/ML
    ml_model_path: str = "./models"
    prediction_confidence_threshold: float = 0.85
    
    # External APIs
    openweather_api_key: str = ""
    
    # Rate Limiting
    rate_limit_window_ms: int = 60000
    rate_limit_max: int = 100
    
    # CORS
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Firebase (Optional - for Firebase Authentication support)
    firebase_project_id: str = ""
    firebase_api_key: str = ""
    firebase_auth_domain: str = ""
    firebase_storage_bucket: str = ""
    firebase_messaging_sender_id: str = ""
    firebase_app_id: str = ""
    firebase_measurement_id: str = ""
    google_application_credentials: str = ""
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra environment variables


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
