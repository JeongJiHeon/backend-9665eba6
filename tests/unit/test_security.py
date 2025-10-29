"""Unit tests for security utilities."""

import pytest
from datetime import datetime, timedelta

from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token
)


class TestPasswordHashing:
    """Test password hashing functions."""
    
    def test_hash_password(self):
        """Test password hashing."""
        password = "TestPassword123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert len(hashed) > 0
    
    def test_verify_password(self):
        """Test password verification."""
        password = "TestPassword123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
        assert verify_password("WrongPassword", hashed) is False


class TestJWTTokens:
    """Test JWT token functions."""
    
    def test_create_access_token(self):
        """Test access token creation."""
        data = {"sub": "user_id_123"}
        token = create_access_token(data)
        
        assert token is not None
        assert len(token) > 0
        
        # Decode and verify
        payload = decode_token(token)
        assert payload["sub"] == "user_id_123"
        assert payload["type"] == "access"
    
    def test_create_refresh_token(self):
        """Test refresh token creation."""
        data = {"sub": "user_id_123"}
        token = create_refresh_token(data)
        
        assert token is not None
        assert len(token) > 0
        
        # Decode and verify
        payload = decode_token(token)
        assert payload["sub"] == "user_id_123"
        assert payload["type"] == "refresh"
    
    def test_token_with_custom_expiry(self):
        """Test token with custom expiry."""
        data = {"sub": "user_id_123"}
        expires_delta = timedelta(minutes=5)
        token = create_access_token(data, expires_delta=expires_delta)
        
        payload = decode_token(token)
        
        # Check expiry is approximately 5 minutes from now
        exp_time = datetime.fromtimestamp(payload["exp"])
        now = datetime.utcnow()
        time_diff = (exp_time - now).total_seconds()
        
        assert 250 < time_diff < 350  # Allow some variance
