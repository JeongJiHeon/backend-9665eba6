"""Integration tests for authentication endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.integration
class TestAuthEndpoints:
    """Test authentication endpoints."""
    
    async def test_register_user(self, client: AsyncClient, sample_user_data):
        """Test user registration."""
        response = await client.post(
            "/api/v1/auth/register",
            json=sample_user_data
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == sample_user_data["email"]
        assert data["name"] == sample_user_data["name"]
        assert "id" in data
        assert "created_at" in data
    
    async def test_register_duplicate_email(
        self,
        client: AsyncClient,
        sample_user_data
    ):
        """Test registering with duplicate email."""
        # Register first user
        await client.post("/api/v1/auth/register", json=sample_user_data)
        
        # Try to register again
        response = await client.post(
            "/api/v1/auth/register",
            json=sample_user_data
        )
        
        assert response.status_code == 409
    
    async def test_login(self, client: AsyncClient, sample_user):
        """Test user login."""
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "TestPassword123"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
    
    async def test_login_invalid_credentials(
        self,
        client: AsyncClient,
        sample_user
    ):
        """Test login with invalid credentials."""
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "WrongPassword"
            }
        )
        
        assert response.status_code == 401
    
    async def test_refresh_token(self, client: AsyncClient, sample_user):
        """Test token refresh."""
        # Login first
        login_response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "TestPassword123"
            }
        )
        refresh_token = login_response.json()["refresh_token"]
        
        # Refresh token
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
