"""Event management endpoints."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.api.deps import get_current_user, get_event_service
from app.db.models import User
from app.schemas.event import EventCreate, EventUpdate, EventResponse, EventListResponse
from app.services.event_service import EventService
from app.utils.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create event from natural language",
    description="Create a calendar event by providing natural language description. AI will parse the text and create the event.",
    responses={
        201: {"description": "Event created successfully"},
        400: {"description": "Invalid input or AI parsing failed"},
        401: {"description": "Not authenticated"}
    }
)
async def create_event(
    event_data: EventCreate,
    current_user: User = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
) -> EventResponse:
    """Create event from natural language.
    
    Args:
        event_data: Event creation data with natural language input
        current_user: Current authenticated user
        event_service: Event service
        
    Returns:
        Created event
        
    Raises:
        HTTPException: If event creation fails
    """
    try:
        return await event_service.create_event(
            user_id=current_user.id,
            event_data=event_data
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "",
    response_model=List[EventResponse],
    summary="List events",
    description="Get list of user's events with pagination"
)
async def list_events(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=100, description="Maximum number of records to return"),
    current_user: User = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
) -> List[EventResponse]:
    """List user's events.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        current_user: Current authenticated user
        event_service: Event service
        
    Returns:
        List of events
    """
    return await event_service.list_events(
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )


@router.get(
    "/{event_id}",
    response_model=EventResponse,
    summary="Get event",
    description="Get event by ID"
)
async def get_event(
    event_id: str,
    current_user: User = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
) -> EventResponse:
    """Get event by ID.
    
    Args:
        event_id: Event ID
        current_user: Current authenticated user
        event_service: Event service
        
    Returns:
        Event
        
    Raises:
        HTTPException: If event not found
    """
    event = await event_service.get_event(
        event_id=event_id,
        user_id=current_user.id
    )
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    return event


@router.put(
    "/{event_id}",
    response_model=EventResponse,
    summary="Update event",
    description="Update event details"
)
async def update_event(
    event_id: str,
    update_data: EventUpdate,
    current_user: User = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
) -> EventResponse:
    """Update event.
    
    Args:
        event_id: Event ID
        update_data: Update data
        current_user: Current authenticated user
        event_service: Event service
        
    Returns:
        Updated event
        
    Raises:
        HTTPException: If event not found
    """
    event = await event_service.update_event(
        event_id=event_id,
        user_id=current_user.id,
        update_data=update_data
    )
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    return event


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete event",
    description="Delete event (also removes from Google Calendar if synced)"
)
async def delete_event(
    event_id: str,
    current_user: User = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
) -> None:
    """Delete event.
    
    Args:
        event_id: Event ID
        current_user: Current authenticated user
        event_service: Event service
        
    Raises:
        HTTPException: If event not found
    """
    deleted = await event_service.delete_event(
        event_id=event_id,
        user_id=current_user.id
    )
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
