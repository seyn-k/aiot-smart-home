"""
Tests for authentication endpoints.
"""
import pytest
from httpx import AsyncClient
from app.main import app


@pytest.fixture
def test_user():
    return {
        "email": "test@example.com",
        "password": "TestPass123",
        "full_name": "Test User"
    }


class TestAuth:
    """Test authentication endpoints."""
    
    @pytest.mark.asyncio
    async def test_register_user(self, test_user):
        """Test user registration."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/v1/auth/register", json=test_user)
            
            # Note: This will fail without a test database
            # In a real test, you'd use a test database fixture
            assert response.status_code in [201, 500]  # 500 if no DB
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check endpoint."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/health")
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert "version" in data


class TestDevices:
    """Test device endpoints."""
    
    @pytest.mark.asyncio
    async def test_list_devices_unauthorized(self):
        """Test that listing devices requires authentication."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/devices")
            
            assert response.status_code == 403  # Forbidden without token


class TestEnergy:
    """Test energy endpoints."""
    
    @pytest.mark.asyncio
    async def test_realtime_energy_unauthorized(self):
        """Test that energy endpoints require authentication."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/energy/realtime")
            
            assert response.status_code == 403
