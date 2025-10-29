"""API dependencies."""

from typing import AsyncGenerator
from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import verify_token
from app.db.session import get_db
from app.db.models import User
from app.services.ai_agent import AIAgentService
from app.services.google_calendar import GoogleCalendarService
from app.services.event_service import EventService


async def get_current_user(
    user_id: str = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Get current authenticated user.
    
    Args:
        user_id: User ID from token
        db: Database session
        
    Returns:
        Current user
        
    Raises:
        HTTPException: If user not found
    """
    result = await db.execute(
        select(User).where(User.id == user_id, User.is_active == True)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


def get_ai_agent() -> AIAgentService:
    """Get AI agent service.
    
    Returns:
        AI agent service
    """
    return AIAgentService()


def get_calendar_service() -> GoogleCalendarService:
    """Get Google Calendar service.
    
    Returns:
        Google Calendar service
    """
    return GoogleCalendarService()


async def get_event_service(
    db: AsyncSession = Depends(get_db),
    ai_agent: AIAgentService = Depends(get_ai_agent),
    calendar_service: GoogleCalendarService = Depends(get_calendar_service)
) -> EventService:
    """Get event service.
    
    Args:
        db: Database session
        ai_agent: AI agent service
        calendar_service: Google Calendar service
        
    Returns:
        Event service
    """
    return EventService(db, ai_agent, calendar_service)
