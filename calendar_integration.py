import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from datetime import datetime, timedelta
import pickle

class GoogleCalendar:
    """
    Google Calendar integration for syncing study sessions
    """
    
    SCOPES = ['https://www.googleapis.com/auth/calendar']
    
    def __init__(self):
        self.client_id = os.getenv('GOOGLE_CLIENT_ID')
        self.client_secret = os.getenv('GOOGLE_CLIENT_SECRET')
        self.redirect_uri = os.getenv('GOOGLE_REDIRECT_URI', 'http://localhost:5000/callback')
        self.credentials = None
        self.service = None
    
    def get_authorization_url(self):
        """
        Get the authorization URL for OAuth
        """
        if not self.client_id or not self.client_secret:
            raise Exception("Google OAuth credentials not configured. Please set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env file")
        
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [self.redirect_uri]
                }
            },
            self.SCOPES
        )
        
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'
        )
        
        return authorization_url
    
    def handle_callback(self, code):
        """
        Handle the OAuth callback and get access token
        """
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [self.redirect_uri]
                }
            },
            self.SCOPES
        )
        
        flow.fetch_token(code=code)
        credentials = flow.credentials
        
        self.credentials = credentials
        self.service = build('calendar', 'v3', credentials=credentials)
        
        return credentials.token
    
    def set_access_token(self, token):
        """
        Set access token from stored credentials
        """
        self.credentials = Credentials(
            token=token,
            refresh_token=None,
            token_uri='https://oauth2.googleapis.com/token',
            client_id=self.client_id,
            client_secret=self.client_secret,
            scopes=self.SCOPES
        )
        self.service = build('calendar', 'v3', credentials=self.credentials)
    
    def create_event(self, title, start_time, duration_hours, description=''):
        """
        Create a calendar event
        
        Args:
            title: Event title
            start_time: datetime object for start time
            duration_hours: Duration in hours
            description: Event description
        """
        if not self.service:
            raise Exception("Calendar service not initialized. Please authenticate first.")
        
        end_time = start_time + timedelta(hours=duration_hours)
        
        event = {
            'summary': title,
            'description': description,
            'start': {
                'dateTime': start_time.isoformat(),
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': end_time.isoformat(),
                'timeZone': 'UTC',
            },
            'reminders': {
                'useDefault': False,
                'overrides': [
                    {'method': 'email', 'minutes': 24 * 60},  # 24 hours before
                    {'method': 'popup', 'minutes': 15},  # 15 minutes before
                ],
            },
        }
        
        try:
            created_event = self.service.events().insert(
                calendarId='primary',
                body=event
            ).execute()
            
            print(f"Created event: {created_event.get('htmlLink')}")
            return created_event
        except Exception as e:
            print(f"Error creating calendar event: {str(e)}")
            raise
    
    def list_upcoming_events(self, max_results=10):
        """
        List upcoming events from the calendar
        """
        if not self.service:
            raise Exception("Calendar service not initialized")
        
        now = datetime.utcnow().isoformat() + 'Z'
        
        events_result = self.service.events().list(
            calendarId='primary',
            timeMin=now,
            maxResults=max_results,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        return events
    
    def delete_event(self, event_id):
        """
        Delete a calendar event
        """
        if not self.service:
            raise Exception("Calendar service not initialized")
        
        self.service.events().delete(
            calendarId='primary',
            eventId=event_id
        ).execute()


