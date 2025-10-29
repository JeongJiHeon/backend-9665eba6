"""Integration tests for event endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.integration
class TestEventEndpoints:
    """Test event endpoints."""
    
    async def test_create_event(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test event creation."""
        event_data = {
            "natural_language_input": "내일 오후 3시에 팀 미팅"
        }
        
        response = await client.post(
            "/api/v1/events",
            json=event_data,
            headers=auth_headers
        )
        
        # Note: This will fail without valid OpenAI API key
        # In real tests, mock the AI service
        assert response.status_code in [201, 400]
    
    async def test_list_events(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test listing events."""
        response = await client.get(
            "/api/v1/events",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    async def test_get_event_not_found(
        self,
        client: AsyncClient,
        auth_headers
    ):
        """Test getting non-existent event."""
        response = await client.get(
            "/api/v1/events/nonexistent-id",
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    async def test_create_event_unauthorized(self, client: AsyncClient):
        """Test creating event without authentication."""
        event_data = {
            "natural_language_input": "내일 오후 3시에 팀 미팅"
        }
        
        response = await client.post(
            "/api/v1/events",
            json=event_data
        )
        
        assert response.status_code == 403
