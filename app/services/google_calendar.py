"""Google Calendar integration service."""

from datetime import datetime
from typing import Optional, Dict, Any
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.core.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


class GoogleCalendarService:
    """Service for Google Calendar integration."""
    
    SCOPES = [
        'https://www.googleapis.com/auth/calendar',
        'https://www.googleapis.com/auth/userinfo.email',
        'openid'
    ]
    
    def __init__(self):
        """Initialize Google Calendar service."""
        self.client_config = {
            "web": {
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.GOOGLE_REDIRECT_URI]
            }
        }
    
    def get_authorization_url(self, state: Optional[str] = None) -> str:
        """Get Google OAuth authorization URL.
        
        Args:
            state: State parameter for CSRF protection
            
        Returns:
            Authorization URL
        """
        flow = Flow.from_client_config(
            self.client_config,
            scopes=self.SCOPES,
            redirect_uri=settings.GOOGLE_REDIRECT_URI
        )
        
        if state:
            flow.state = state
        
        auth_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'
        )
        
        logger.info("generated_auth_url", url=auth_url)
        return auth_url
    
    async def exchange_code_for_tokens(
        self,
        code: str
    ) -> Dict[str, Any]:
        """Exchange authorization code for tokens.
        
        Args:
            code: Authorization code from Google
            
        Returns:
            Token information including access_token, refresh_token, etc.
            
        Raises:
            ValueError: If token exchange fails
        """
        try:
            flow = Flow.from_client_config(
                self.client_config,
                scopes=self.SCOPES,
                redirect_uri=settings.GOOGLE_REDIRECT_URI
            )
            
            flow.fetch_token(code=code)
            credentials = flow.credentials
            
            # Get user info
            user_info = await self._get_user_info(credentials)
            
            token_data = {
                "access_token": credentials.token,
                "refresh_token": credentials.refresh_token,
                "token_expiry": credentials.expiry,
                "google_email": user_info.get("email"),
                "google_user_id": user_info.get("id")
            }
            
            logger.info(
                "exchanged_tokens",
                email=token_data["google_email"]
            )
            
            return token_data
            
        except Exception as e:
            logger.error("token_exchange_failed", error=str(e))
            raise ValueError(f"Failed to exchange code for tokens: {str(e)}")
    
    async def _get_user_info(self, credentials: Credentials) -> Dict[str, Any]:
        """Get user info from Google.
        
        Args:
            credentials: Google OAuth credentials
            
        Returns:
            User information
        """
        try:
            service = build('oauth2', 'v2', credentials=credentials)
            user_info = service.userinfo().get().execute()
            return user_info
        except HttpError as e:
            logger.error("get_user_info_failed", error=str(e))
            raise ValueError(f"Failed to get user info: {str(e)}")
    
    async def create_event(
        self,
        access_token: str,
        refresh_token: Optional[str],
        token_expiry: Optional[datetime],
        title: str,
        start_time: datetime,
        end_time: datetime,
        description: Optional[str] = None,
        location: Optional[str] = None
    ) -> str:
        """Create event in Google Calendar.
        
        Args:
            access_token: Google access token
            refresh_token: Google refresh token
            token_expiry: Token expiry time
            title: Event title
            start_time: Event start time
            end_time: Event end time
            description: Event description
            location: Event location
            
        Returns:
            Google Calendar event ID
            
        Raises:
            ValueError: If event creation fails
        """
        try:
            # Create credentials
            credentials = Credentials(
                token=access_token,
                refresh_token=refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=settings.GOOGLE_CLIENT_ID,
                client_secret=settings.GOOGLE_CLIENT_SECRET,
                scopes=self.SCOPES
            )
            
            if token_expiry:
                credentials.expiry = token_expiry
            
            # Build calendar service
            service = build('calendar', 'v3', credentials=credentials)
            
            # Create event
            event = {
                'summary': title,
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': 'Asia/Seoul',
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': 'Asia/Seoul',
                },
            }
            
            if description:
                event['description'] = description
            
            if location:
                event['location'] = location
            
            # Insert event
            result = service.events().insert(
                calendarId='primary',
                body=event
            ).execute()
            
            event_id = result.get('id')
            
            logger.info(
                "created_calendar_event",
                event_id=event_id,
                title=title
            )
            
            return event_id
            
        except HttpError as e:
            logger.error("create_event_failed", error=str(e))
            raise ValueError(f"Failed to create calendar event: {str(e)}")
        except Exception as e:
            logger.error("unexpected_error", error=str(e))
            raise ValueError(f"Unexpected error creating event: {str(e)}")
    
    async def delete_event(
        self,
        access_token: str,
        refresh_token: Optional[str],
        token_expiry: Optional[datetime],
        event_id: str
    ) -> None:
        """Delete event from Google Calendar.
        
        Args:
            access_token: Google access token
            refresh_token: Google refresh token
            token_expiry: Token expiry time
            event_id: Google Calendar event ID
            
        Raises:
            ValueError: If event deletion fails
        """
        try:
            # Create credentials
            credentials = Credentials(
                token=access_token,
                refresh_token=refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=settings.GOOGLE_CLIENT_ID,
                client_secret=settings.GOOGLE_CLIENT_SECRET,
                scopes=self.SCOPES
            )
            
            if token_expiry:
                credentials.expiry = token_expiry
            
            # Build calendar service
            service = build('calendar', 'v3', credentials=credentials)
            
            # Delete event
            service.events().delete(
                calendarId='primary',
                eventId=event_id
            ).execute()
            
            logger.info("deleted_calendar_event", event_id=event_id)
            
        except HttpError as e:
            logger.error("delete_event_failed", error=str(e))
            raise ValueError(f"Failed to delete calendar event: {str(e)}")
