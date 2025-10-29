"""Event schemas."""

from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, validator


class EventCreate(BaseModel):
    """Schema for event creation with natural language."""
    
    natural_language_input: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Natural language description of the event",
        examples=["내일 오후 3시에 팀 미팅", "다음주 월요일 10시부터 12시까지 프로젝트 회의"]
    )


class EventUpdate(BaseModel):
    """Schema for event update."""
    
    title: Optional[str] = Field(None, max_length=255, description="Event title")
    description: Optional[str] = Field(None, description="Event description")
    start_time: Optional[datetime] = Field(None, description="Event start time")
    end_time: Optional[datetime] = Field(None, description="Event end time")
    location: Optional[str] = Field(None, max_length=255, description="Event location")
    
    @validator('end_time')
    def validate_end_time(cls, v, values):
        """Validate end time is after start time."""
        if v and 'start_time' in values and values['start_time']:
            if v <= values['start_time']:
                raise ValueError('End time must be after start time')
        return v


class EventResponse(BaseModel):
    """Schema for event response."""
    
    id: str = Field(..., description="Event ID")
    user_id: str = Field(..., description="User ID")
    title: str = Field(..., description="Event title")
    description: Optional[str] = Field(None, description="Event description")
    start_time: datetime = Field(..., description="Event start time")
    end_time: datetime = Field(..., description="Event end time")
    location: Optional[str] = Field(None, description="Event location")
    natural_language_input: str = Field(..., description="Original natural language input")
    ai_parsed_data: Optional[Dict[str, Any]] = Field(None, description="AI parsed data")
    google_event_id: Optional[str] = Field(None, description="Google Calendar event ID")
    status: str = Field(..., description="Event status (pending, created, synced, failed)")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        """Pydantic config."""
        from_attributes = True


class EventListResponse(BaseModel):
    """Schema for event list response."""
    
    events: list[EventResponse] = Field(..., description="List of events")
    total: int = Field(..., description="Total number of events")


class AIParseResponse(BaseModel):
    """Schema for AI parse response."""
    
    title: str = Field(..., description="Parsed event title")
    description: Optional[str] = Field(None, description="Parsed event description")
    start_time: datetime = Field(..., description="Parsed start time")
    end_time: datetime = Field(..., description="Parsed end time")
    location: Optional[str] = Field(None, description="Parsed location")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Parsing confidence score")
