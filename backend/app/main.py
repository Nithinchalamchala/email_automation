from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.db import Base, engine
from app.api import auth, emails, drafts, settings as user_settings

# Create DB Tables on startup in Dev Environment
# In a full production env, you would run Alembic migrations instead,
# but for local dev simplicity, this ensures all tables exist immediately.
if settings.ENV == "dev":
    try:
        # Import models so SQLAlchemy discovers them
        import app.models
        Base.metadata.create_all(bind=engine)
        print("Database tables initialized successfully.")
    except Exception as e:
        print(f"Error initializing database tables: {e}")

# Initialize FastAPI App
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API for HERMES (Gmail-integrated AI Draft Generator)",
    version="1.0.0",
)

# CORS Policy Configuration
# Allows the Next.js frontend (running on http://localhost:3000) to query the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For local development ease, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Sub-Routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(emails.router, prefix="/api/v1")
app.include_router(drafts.router, prefix="/api/v1")
app.include_router(user_settings.router, prefix="/api/v1")


@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "environment": settings.ENV,
        "llm_provider": settings.LLM_PROVIDER
    }
