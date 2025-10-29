"""Event and calendar connection models."""

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.db.base import BaseModel


class Event(BaseModel):
    """Event model for storing calendar events."""
    
    __tablename__ = "events"
    
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    location = Column(String(255))
    
    # Natural language input from user
    natural_language_input = Column(Text, nullable=False)
    
    # AI parsed data (stored as JSON)
    ai_parsed_data = Column(JSON)
    
    # Google Calendar event ID
    google_event_id = Column(String(255), unique=True, index=True)
    
    # Status: pending, created, synced, failed
    status = Column(String(50), default="pending", nullable=False, index=True)
    
    # Error message if failed
    error_message = Column(Text)
    
    # Relationships
    user = relationship("User", back_populates="events")
    
    def __repr__(self):
        """String representation."""
        return f"<Event(id={self.id}, title={self.title})>"


class CalendarConnection(BaseModel):
    """Google Calendar connection model."""
    
    __tablename__ = "calendar_connections"
    
    user_id = Column(String, ForeignKey("users.id"), nullable=False, unique=True, index=True)
    
    # Google OAuth tokens
    access_token = Column(Text, nullable=False)
    refresh_token = Column(Text)
    token_expiry = Column(DateTime(timezone=True))
    
    # Google user info
    google_email = Column(String(255), nullable=False)
    google_user_id = Column(String(255), nullable=False)
    
    # Connection status
    is_connected = Column(String(50), default=True, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="calendar_connection")
    
    def __repr__(self):
        """String representation."""
        return f"<CalendarConnection(user_id={self.user_id}, email={self.google_email})>"
