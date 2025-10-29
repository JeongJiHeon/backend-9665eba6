"""Integration tests for user endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.integration
class TestUserEndpoints:
    """Test user endpoints."""
    
    async def test_get_current_user(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test getting current user information."""
        response = await client.get(
            "/api/v1/users/me",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["name"] == "Test User"
        assert "id" in data
    
    async def test_update_current_user(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test updating current user."""
        update_data = {
            "name": "Updated Name"
        }
        
        response = await client.put(
            "/api/v1/users/me",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
    
    async def test_change_password(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test changing password."""
        password_data = {
            "old_password": "TestPassword123",
            "new_password": "NewPassword456"
        }
        
        response = await client.post(
            "/api/v1/users/me/password",
            json=password_data,
            headers=auth_headers
        )
        
        assert response.status_code == 204
    
    async def test_change_password_wrong_old(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test changing password with wrong old password."""
        password_data = {
            "old_password": "WrongPassword",
            "new_password": "NewPassword456"
        }
        
        response = await client.post(
            "/api/v1/users/me/password",
            json=password_data,
            headers=auth_headers
        )
        
        assert response.status_code == 400
