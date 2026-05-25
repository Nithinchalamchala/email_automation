import os
import json
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from app.core.config import settings
from app.core.security import encrypt_token, decrypt_token


class GmailService:
    SCOPES = [
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/gmail.compose"
    ]

    @staticmethod
    def get_client_config() -> Optional[Dict[str, Any]]:
        """
        Dynamically constructs Google client configuration from settings environment variables.
        Falls back to loading a local credentials.json file if available in the workspace.
        """
        if settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET:
            return {
                "web": {
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                    "redirect_uris": [settings.GOOGLE_REDIRECT_URI],
                }
            }
        
        # Fallback to local file
        credentials_path = "/app/credentials.json"
        if os.path.exists(credentials_path):
            try:
                with open(credentials_path, "r") as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading credentials.json: {e}")
                
        return None

    @classmethod
    def get_oauth_flow(cls, state: Optional[str] = None) -> Optional[Flow]:
        """
        Initializes and returns the Google OAuth Flow object.
        """
        config = cls.get_client_config()
        if not config:
            return None
            
        flow = Flow.from_client_config(
            client_config=config,
            scopes=cls.SCOPES,
            state=state
        )
        flow.redirect_uri = settings.GOOGLE_REDIRECT_URI
        return flow

    @classmethod
    def build_credentials_object(cls, user_gmail_token: str, user_refresh_token: str) -> Optional[Credentials]:
        """
        Reconstructs a google-auth Credentials object from decrypted tokens stored in DB.
        Decrypts access and refresh tokens dynamically.
        """
        if not user_gmail_token or not user_refresh_token:
            return None
            
        try:
            decrypted_access = decrypt_token(user_gmail_token)
            decrypted_refresh = decrypt_token(user_refresh_token)
            
            # Gmail token contains serialized access token metadata in JSON or raw token string
            # If it's a JSON string (which we will save), parse it
            token_info = {}
            try:
                token_info = json.loads(decrypted_access)
            except json.JSONDecodeError:
                # Raw access token string
                token_info = {"access_token": decrypted_access}
                
            return Credentials(
                token=token_info.get("access_token"),
                refresh_token=decrypted_refresh,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=settings.GOOGLE_CLIENT_ID,
                client_secret=settings.GOOGLE_CLIENT_SECRET,
                scopes=cls.SCOPES
            )
        except Exception as e:
            print(f"Error building credentials object: {e}")
            return None

    @classmethod
    def get_gmail_client(cls, credentials: Credentials):
        """
        Builds the googleapiclient Gmail service.
        Automatically refreshes expired access tokens.
        """
        if credentials and credentials.expired and credentials.refresh_token:
            try:
                credentials.refresh(Request())
            except Exception as e:
                print(f"Failed to refresh OAuth credentials: {e}")
                
        return build("gmail", "v1", credentials=credentials)

    @classmethod
    def fetch_user_profile(cls, credentials: Credentials) -> Dict[str, Any]:
        """
        Calls Gmail's getProfile API to fetch the authenticated user's email.
        """
        service = cls.get_gmail_client(credentials)
        profile = service.users().getProfile(userId="me").execute()
        return profile

    @classmethod
    def create_draft(cls, credentials: Credentials, to_email: str, subject: str, body_text: str, thread_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Creates an email draft in the user's Gmail drafts folder.
        Supports linking to a conversation thread if thread_id is provided.
        """
        import base64
        from email.mime.text import MIMEText

        service = cls.get_gmail_client(credentials)
        
        # Build MIME Message
        message = MIMEText(body_text)
        message["to"] = to_email
        message["subject"] = subject
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
        
        draft_body = {"message": {"raw": raw_message}}
        if thread_id:
            draft_body["message"]["threadId"] = thread_id

        # Write to Gmail
        result = service.users().drafts().create(userId="me", body=draft_body).execute()
        return result
