"""Event service for managing calendar events."""

from typing import List, Optional
from datetime import datetime
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Event, CalendarConnection
from app.schemas.event import EventCreate, EventUpdate, EventResponse
from app.services.ai_agent import AIAgentService
from app.services.google_calendar import GoogleCalendarService
from app.utils.logging import get_logger

logger = get_logger(__name__)


class EventService:
    """Service for managing events."""
    
    def __init__(
        self,
        db: AsyncSession,
        ai_agent: AIAgentService,
        calendar_service: GoogleCalendarService
    ):
        """Initialize event service.
        
        Args:
            db: Database session
            ai_agent: AI agent service
            calendar_service: Google Calendar service
        """
        self.db = db
        self.ai_agent = ai_agent
        self.calendar_service = calendar_service
    
    async def create_event(
        self,
        user_id: str,
        event_data: EventCreate
    ) -> EventResponse:
        """Create event from natural language input.
        
        Args:
            user_id: User ID
            event_data: Event creation data
            
        Returns:
            Created event
            
        Raises:
            ValueError: If event creation fails
        """
        logger.info(
            "creating_event",
            user_id=user_id,
            input=event_data.natural_language_input
        )
        
        try:
            # Parse natural language with AI
            parsed_data = await self.ai_agent.parse_natural_language(
                event_data.natural_language_input
            )
            
            # Create event in database
            event = Event(
                user_id=user_id,
                title=parsed_data.title,
                description=parsed_data.description,
                start_time=parsed_data.start_time,
                end_time=parsed_data.end_time,
                location=parsed_data.location,
                natural_language_input=event_data.natural_language_input,
                ai_parsed_data={
                    "title": parsed_data.title,
                    "description": parsed_data.description,
                    "start_time": parsed_data.start_time.isoformat(),
                    "end_time": parsed_data.end_time.isoformat(),
                    "location": parsed_data.location,
                    "confidence": parsed_data.confidence
                },
                status="pending"
            )
            
            self.db.add(event)
            await self.db.flush()
            
            # Try to sync with Google Calendar if connected
            await self._sync_to_google_calendar(event)
            
            await self.db.commit()
            await self.db.refresh(event)
            
            logger.info(
                "event_created",
                event_id=event.id,
                title=event.title,
                status=event.status
            )
            
            return EventResponse.model_validate(event)
            
        except Exception as e:
            await self.db.rollback()
            logger.error("event_creation_failed", error=str(e))
            raise ValueError(f"Failed to create event: {str(e)}")
    
    async def _sync_to_google_calendar(self, event: Event) -> None:
        """Sync event to Google Calendar.
        
        Args:
            event: Event to sync
        """
        try:
            # Get calendar connection
            result = await self.db.execute(
                select(CalendarConnection).where(
                    and_(
                        CalendarConnection.user_id == event.user_id,
                        CalendarConnection.is_connected == True
                    )
                )
            )
            connection = result.scalar_one_or_none()
            
            if not connection:
                logger.info(
                    "no_calendar_connection",
                    event_id=event.id
                )
                event.status = "created"
                return
            
            # Create event in Google Calendar
            google_event_id = await self.calendar_service.create_event(
                access_token=connection.access_token,
                refresh_token=connection.refresh_token,
                token_expiry=connection.token_expiry,
                title=event.title,
                start_time=event.start_time,
                end_time=event.end_time,
                description=event.description,
                location=event.location
            )
            
            event.google_event_id = google_event_id
            event.status = "synced"
            
            logger.info(
                "synced_to_google",
                event_id=event.id,
                google_event_id=google_event_id
            )
            
        except Exception as e:
            logger.error(
                "sync_failed",
                event_id=event.id,
                error=str(e)
            )
            event.status = "failed"
            event.error_message = str(e)
    
    async def get_event(
        self,
        event_id: str,
        user_id: str
    ) -> Optional[EventResponse]:
        """Get event by ID.
        
        Args:
            event_id: Event ID
            user_id: User ID
            
        Returns:
            Event if found
        """
        result = await self.db.execute(
            select(Event).where(
                and_(
                    Event.id == event_id,
                    Event.user_id == user_id,
                    Event.is_active == True
                )
            )
        )
        event = result.scalar_one_or_none()
        
        if event:
            return EventResponse.model_validate(event)
        return None
    
    async def list_events(
        self,
        user_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[EventResponse]:
        """List user's events.
        
        Args:
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of events
        """
        result = await self.db.execute(
            select(Event)
            .where(
                and_(
                    Event.user_id == user_id,
                    Event.is_active == True
                )
            )
            .order_by(Event.start_time.desc())
            .offset(skip)
            .limit(limit)
        )
        events = result.scalars().all()
        
        return [EventResponse.model_validate(event) for event in events]
    
    async def update_event(
        self,
        event_id: str,
        user_id: str,
        update_data: EventUpdate
    ) -> Optional[EventResponse]:
        """Update event.
        
        Args:
            event_id: Event ID
            user_id: User ID
            update_data: Update data
            
        Returns:
            Updated event if found
        """
        result = await self.db.execute(
            select(Event).where(
                and_(
                    Event.id == event_id,
                    Event.user_id == user_id,
                    Event.is_active == True
                )
            )
        )
        event = result.scalar_one_or_none()
        
        if not event:
            return None
        
        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(event, field, value)
        
        await self.db.commit()
        await self.db.refresh(event)
        
        logger.info("event_updated", event_id=event_id)
        
        return EventResponse.model_validate(event)
    
    async def delete_event(
        self,
        event_id: str,
        user_id: str
    ) -> bool:
        """Delete event (soft delete).
        
        Args:
            event_id: Event ID
            user_id: User ID
            
        Returns:
            True if deleted, False if not found
        """
        result = await self.db.execute(
            select(Event).where(
                and_(
                    Event.id == event_id,
                    Event.user_id == user_id,
                    Event.is_active == True
                )
            )
        )
        event = result.scalar_one_or_none()
        
        if not event:
            return False
        
        # Try to delete from Google Calendar
        if event.google_event_id:
            try:
                result = await self.db.execute(
                    select(CalendarConnection).where(
                        CalendarConnection.user_id == user_id
                    )
                )
                connection = result.scalar_one_or_none()
                
                if connection:
                    await self.calendar_service.delete_event(
                        access_token=connection.access_token,
                        refresh_token=connection.refresh_token,
                        token_expiry=connection.token_expiry,
                        event_id=event.google_event_id
                    )
            except Exception as e:
                logger.error(
                    "google_delete_failed",
                    event_id=event_id,
                    error=str(e)
                )
        
        # Soft delete
        event.is_active = False
        await self.db.commit()
        
        logger.info("event_deleted", event_id=event_id)
        
        return True
