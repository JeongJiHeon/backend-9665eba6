"""Google Calendar integration endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_calendar_service
from app.db.session import get_db
from app.db.models import User, CalendarConnection
from app.schemas.calendar import (
    CalendarConnectionResponse,
    GoogleAuthURL,
    CalendarDisconnectResponse
)
from app.services.google_calendar import GoogleCalendarService
from app.utils.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.get(
    "/auth-url",
    response_model=GoogleAuthURL,
    summary="Get Google OAuth URL",
    description="Get the URL to initiate Google Calendar OAuth flow"
)
async def get_auth_url(
    state: str = Query(None, description="State parameter for CSRF protection"),
    calendar_service: GoogleCalendarService = Depends(get_calendar_service),
    current_user: User = Depends(get_current_user)
) -> GoogleAuthURL:
    """Get Google OAuth authorization URL.
    
    Args:
        state: State parameter for CSRF protection
        calendar_service: Google Calendar service
        current_user: Current authenticated user
        
    Returns:
        Authorization URL
    """
    # Use user ID as state if not provided
    if not state:
        state = current_user.id
    
    auth_url = calendar_service.get_authorization_url(state=state)
    
    logger.info("auth_url_generated", user_id=current_user.id)
    
    return GoogleAuthURL(auth_url=auth_url)


@router.get(
    "/callback",
    response_model=CalendarConnectionResponse,
    summary="Google OAuth callback",
    description="Handle Google OAuth callback and save connection"
)
async def oauth_callback(
    code: str = Query(..., description="Authorization code from Google"),
    state: str = Query(None, description="State parameter"),
    db: AsyncSession = Depends(get_db),
    calendar_service: GoogleCalendarService = Depends(get_calendar_service)
) -> CalendarConnectionResponse:
    """Handle Google OAuth callback.
    
    Args:
        code: Authorization code from Google
        state: State parameter (user ID)
        db: Database session
        calendar_service: Google Calendar service
        
    Returns:
        Calendar connection information
        
    Raises:
        HTTPException: If callback handling fails
    """
    try:
        # Exchange code for tokens
        token_data = await calendar_service.exchange_code_for_tokens(code)
        
        # Get user (use state as user_id)
        if not state:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing state parameter"
            )
        
        result = await db.execute(
            select(User).where(User.id == state)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Check if connection already exists
        result = await db.execute(
            select(CalendarConnection).where(
                CalendarConnection.user_id == user.id
            )
        )
        connection = result.scalar_one_or_none()
        
        if connection:
            # Update existing connection
            connection.access_token = token_data["access_token"]
            connection.refresh_token = token_data.get("refresh_token")
            connection.token_expiry = token_data.get("token_expiry")
            connection.google_email = token_data["google_email"]
            connection.google_user_id = token_data["google_user_id"]
            connection.is_connected = True
        else:
            # Create new connection
            connection = CalendarConnection(
                user_id=user.id,
                access_token=token_data["access_token"],
                refresh_token=token_data.get("refresh_token"),
                token_expiry=token_data.get("token_expiry"),
                google_email=token_data["google_email"],
                google_user_id=token_data["google_user_id"],
                is_connected=True
            )
            db.add(connection)
        
        await db.commit()
        await db.refresh(connection)
        
        logger.info(
            "calendar_connected",
            user_id=user.id,
            google_email=connection.google_email
        )
        
        return CalendarConnectionResponse.model_validate(connection)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "/connection",
    response_model=CalendarConnectionResponse,
    summary="Get calendar connection",
    description="Get current Google Calendar connection status"
)
async def get_connection(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> CalendarConnectionResponse:
    """Get calendar connection.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Calendar connection information
        
    Raises:
        HTTPException: If no connection found
    """
    result = await db.execute(
        select(CalendarConnection).where(
            CalendarConnection.user_id == current_user.id
        )
    )
    connection = result.scalar_one_or_none()
    
    if not connection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No calendar connection found"
        )
    
    return CalendarConnectionResponse.model_validate(connection)


@router.delete(
    "/connection",
    response_model=CalendarDisconnectResponse,
    summary="Disconnect calendar",
    description="Disconnect Google Calendar"
)
async def disconnect_calendar(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> CalendarDisconnectResponse:
    """Disconnect Google Calendar.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Disconnection confirmation
        
    Raises:
        HTTPException: If no connection found
    """
    result = await db.execute(
        select(CalendarConnection).where(
            CalendarConnection.user_id == current_user.id
        )
    )
    connection = result.scalar_one_or_none()
    
    if not connection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No calendar connection found"
        )
    
    # Soft delete
    connection.is_connected = False
    
    await db.commit()
    
    logger.info("calendar_disconnected", user_id=current_user.id)
    
    return CalendarDisconnectResponse(
        message="Calendar disconnected successfully"
    )
