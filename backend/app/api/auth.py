import json
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.db import get_db
from app.core.security import encrypt_token
from app.models.user import User
from app.services.gmail_service import GmailService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.get("/login")
def login():
    """
    Generates and returns the Google OAuth authorization URL.
    If DEV_BYPASS_OAUTH is enabled, returns a mockup landing route instead.
    """
    if settings.DEV_BYPASS_OAUTH:
        # Dev Bypass Mode for simple local frontend testing
        return {
            "auth_url": "http://localhost:3000/dashboard?email=nithin@lumiq.ai&bypass=true",
            "bypass": True,
            "message": "Bypass enabled. Redirecting directly to frontend mockup user."
        }

    flow = GmailService.get_oauth_flow()
    if not flow:
        raise HTTPException(
            status_code=500,
            detail=(
                "Google OAuth credentials are not configured. "
                "Please set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env, "
                "or enable DEV_BYPASS_OAUTH=True for testing."
            )
        )

    # Generate authorization URL
    # access_type="offline" is required to get a refresh token!
    # prompt="consent" forces Google to display the consent screen and return a refresh token every time.
    authorization_url, state = flow.authorization_url(
        access_type="offline",
        prompt="consent",
        include_granted_scopes="true"
    )

    return {
        "auth_url": authorization_url,
        "bypass": False
    }


@router.get("/callback")
def callback(code: str, state: str = None, db: Session = Depends(get_db)):
    """
    Callback endpoint where Google redirects users after consent.
    Exchanges authorization code for access and refresh tokens,
    saves the user in the database, and redirects them to the Next.js frontend.
    """
    if settings.DEV_BYPASS_OAUTH:
        raise HTTPException(status_code=400, detail="Bypass mode active. Use direct dashboard loading.")

    flow = GmailService.get_oauth_flow(state=state)
    if not flow:
        raise HTTPException(status_code=500, detail="OAuth helper failed to initialize.")

    try:
        # Exchange code for tokens
        flow.fetch_token(code=code)
        credentials = flow.credentials
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch authorization tokens: {e}")

    try:
        # Fetch Google Profile
        profile = GmailService.fetch_user_profile(credentials)
        email_address = profile.get("emailAddress")
        if not email_address:
            raise HTTPException(status_code=400, detail="Failed to retrieve user email from Google Profile.")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Gmail API Profile request failed: {e}")

    # Encrypt and package tokens for DB storage
    access_token_data = {
        "access_token": credentials.token,
        "expiry": credentials.expiry.isoformat() if credentials.expiry else None
    }
    encrypted_access = encrypt_token(json.dumps(access_token_data))
    
    # Google ONLY sends refresh_token on the first authorization.
    # By forcing prompt="consent", Google will send it every login callback.
    encrypted_refresh = encrypt_token(credentials.refresh_token) if credentials.refresh_token else None

    # Check if user exists
    user = db.query(User).filter(User.email == email_address).first()
    if not user:
        user = User(
            email=email_address,
            gmail_token=encrypted_access,
            refresh_token=encrypted_refresh,
            style_profile=None  # Triggers onboarding style learner
        )
        db.add(user)
    else:
        user.gmail_token = encrypted_access
        # Only overwrite refresh_token if Google sent a new one
        if encrypted_refresh:
            user.refresh_token = encrypted_refresh
            
    db.commit()
    db.refresh(user)

    # TODO: Trigger Celery task here to begin sent-email style learning in the background!
    print(f"User {email_address} logged in. Initiating style scanning.")

    # Redirect user back to frontend dashboard
    frontend_redirect_url = f"http://localhost:3000/dashboard?email={email_address}"
    return RedirectResponse(url=frontend_redirect_url)


@router.post("/bypass-login")
def bypass_login(email: str = Query("nithin@lumiq.ai", description="Email to create/load in local mockup db"), db: Session = Depends(get_db)):
    """
    Explicit developer endpoint to instantly register a mock user
    with standard style profiles for fast validation without Gmail OAuth.
    """
    user = db.query(User).filter(User.email == email).first()
    if not user:
        # Create standard mockup style profile
        mock_style = {
            "avg_length": 45,
            "tone": "professional-casual",
            "greeting_patterns": ["Hi [name],", "Hey [name],"],
            "closing_patterns": ["Best,", "Cheers,"],
            "emoji_frequency": 0.2,
            "exclamation_usage": 0.15,
            "common_phrases": ["sounds good", "thanks for reaching out", "happy to help", "let me know if"],
            "formality_score": 0.4,
            "response_time_avg": 90
        }
        
        user = User(
            email=email,
            gmail_token=encrypt_token("mock_gmail_token"),
            refresh_token=encrypt_token("mock_refresh_token"),
            style_profile=mock_style
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    return {
        "status": "success",
        "message": "Mock login successful",
        "user": {
            "id": user.id,
            "email": user.email,
            "style_profile": user.style_profile
        }
    }
