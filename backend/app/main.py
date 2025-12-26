"""
AIoT Smart Home - Main Application Entry Point

This is the main FastAPI application that orchestrates all backend services
for the smart home system including device management, energy monitoring,
AI-based automation, and real-time communication.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import structlog

from app.config import settings
from app.api.v1 import router as api_v1_router
from app.core.database import init_db, close_db
from app.core.redis import init_redis, close_redis
from app.services.mqtt_service import mqtt_manager
from app.services.websocket_manager import connection_manager

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events for database, Redis, MQTT, etc.
    """
    # Startup
    logger.info("Starting AIoT Smart Home Backend", version=settings.app_version)
    
    try:
        # Initialize database connection pool
        await init_db()
        logger.info("Database connection established")
        
        # Initialize Redis connection
        await init_redis()
        logger.info("Redis connection established")
        
        # Connect to MQTT broker
        await mqtt_manager.connect()
        logger.info("MQTT broker connected")
        
        yield
        
    finally:
        # Shutdown
        logger.info("Shutting down AIoT Smart Home Backend")
        
        # Close MQTT connection
        await mqtt_manager.disconnect()
        
        # Close all WebSocket connections
        await connection_manager.disconnect_all()
        
        # Close Redis connection
        await close_redis()
        
        # Close database connection pool
        await close_db()
        
        logger.info("Shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="""
    ## AIoT Smart Home Backend API
    
    A production-ready backend for an AI-powered IoT Smart Home system that:
    - Manages smart home devices (plugs, switches, meters, sensors)
    - Collects and analyzes energy usage data
    - Uses AI/ML to learn user patterns and automate device control
    - Provides real-time communication via WebSocket and MQTT
    
    ### Key Features
    - 🔐 **Authentication**: JWT-based auth with refresh tokens
    - 📱 **Device Management**: Register, control, and monitor IoT devices
    - ⚡ **Energy Monitoring**: Real-time and historical energy data
    - 🤖 **AI Automation**: Pattern learning and predictive device control
    - 🔌 **Real-time**: WebSocket for frontend, MQTT for devices
    """,
    version=settings.app_version,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for load balancers and monitoring."""
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "service": settings.app_name,
            "version": settings.app_version
        }
    )


# Include API routers
app.include_router(api_v1_router, prefix="/api/v1")


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle uncaught exceptions gracefully."""
    logger.error(
        "Unhandled exception",
        path=str(request.url),
        method=request.method,
        error=str(exc)
    )
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred"
            }
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="debug" if settings.debug else "info"
    )
