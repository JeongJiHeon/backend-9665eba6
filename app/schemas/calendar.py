"""Calendar connection schemas."""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr


class CalendarConnectionResponse(BaseModel):
    """Schema for calendar connection response."""
    
    id: str = Field(..., description="Connection ID")
    user_id: str = Field(..., description="User ID")
    google_email: EmailStr = Field(..., description="Google account email")
    is_connected: bool = Field(..., description="Connection status")
    token_expiry: Optional[datetime] = Field(None, description="Token expiry time")
    created_at: datetime = Field(..., description="Connection creation time")
    
    class Config:
        """Pydantic config."""
        from_attributes = True


class GoogleAuthURL(BaseModel):
    """Schema for Google OAuth URL."""
    
    auth_url: str = Field(..., description="Google OAuth authorization URL")


class GoogleAuthCallback(BaseModel):
    """Schema for Google OAuth callback."""
    
    code: str = Field(..., description="Authorization code from Google")
    state: Optional[str] = Field(None, description="State parameter for CSRF protection")


class CalendarDisconnectResponse(BaseModel):
    """Schema for calendar disconnection response."""
    
    message: str = Field(..., description="Success message")
    disconnected_at: datetime = Field(default_factory=datetime.utcnow, description="Disconnection timestamp")
