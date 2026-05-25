Problem Statement
Current Problem:
Professionals receive dozens of emails daily that require thoughtful, personalized responses. Writing each reply manually is time-consuming and mentally draining, while existing AI email assistants generate generic, robotic responses that don't match the user's authentic communication style or maintain conversation context.
Our Solution (1-Month MVP):
A HEMES agent based Gmail-integrated AI agent that learns your unique writing style from historical sent emails and automatically generates personalized draft replies for incoming messages. All drafts are saved to Gmail's draft folder for human review and editing before sending, ensuring safety while significantly reducing response time.

MVP Scope: 1-Month Deliverable
What We're Building:
A system that:

✅ Connects to Gmail via OAuth
✅ Fetches new unread emails (excluding spam)
✅ Analyzes your sent email history to learn writing style
✅ Generates personalized draft replies
✅ Saves drafts directly to Gmail (visible in Gmail UI)
✅ Provides a dashboard to review/manage generated drafts
✅ Tracks which drafts were sent/edited for learning

What We're NOT Building (Out of Scope):

❌ Auto-sending emails
❌ Multi-platform (Telegram, WhatsApp, Slack)
❌ Advanced memory systems (full HERMES implementation)
❌ Calendar integration
❌ Meeting scheduling
❌ Complex multi-agent workflows


Detailed 1-Month Feature Set
Core Features:
1. Gmail Integration

OAuth 2.0 authentication
Read access to inbox and sent emails
Write access to drafts folder
Webhook/polling for new emails (start with polling every 5 mins)

2. Style Learning Module
Input: Last 200-500 sent emails
Output: Style profile including:
  - Average response length
  - Greeting/closing patterns
  - Tone (formal/casual)
  - Emoji usage frequency
  - Common phrases/vocabulary
  - Sentence structure patterns
3. Smart Email Processing

Filter out spam automatically (use Gmail's spam labels)
Detect email type: question, request, FYI, meeting invite
Extract thread context (conversation history)
Identify sender relationship (frequency of communication)

4. Draft Generation Engine
For each new email:
  1. Retrieve conversation thread history
  2. Load user's style profile
  3. Generate draft response using LLM (Claude/GPT-4)
  4. Apply style constraints (length, tone, vocabulary)
  5. Save draft to Gmail drafts folder
  6. Log draft metadata in local database
5. Dashboard Interface
Main View:
┌─────────────────────────────────────────────┐
│  📧 Pending Drafts (12)                     │
├─────────────────────────────────────────────┤
│                                             │
│  From: sarah@company.com                    │
│  Subject: Q2 Roadmap Discussion             │
│  Generated: 5 mins ago                      │
│  [Preview Draft] [Open in Gmail]            │
│  Confidence: ⭐⭐⭐⭐☆ (85%)                  │
│                                             │
│  ─────────────────────────────────────────  │
│                                             │
│  From: john@client.com                      │
│  Subject: Contract Review                   │
│  Generated: 15 mins ago                     │
│  [Preview Draft] [Open in Gmail]            │
│  Confidence: ⭐⭐⭐☆☆ (65%)                  │
│                                             │
└─────────────────────────────────────────────┘

Features:
- List of all generated drafts
- Click to preview full draft
- "Open in Gmail" button → deep link to Gmail draft
- Confidence score per draft
- Filter by: pending/sent/deleted
- Search by sender/subject
6. Learning Feedback Loop
Track user actions:
  ✓ Draft sent without edits → Strong positive signal
  ✓ Draft edited then sent → Capture edits for learning
  ✓ Draft deleted → Negative signal
  ✓ No action taken → Neutral

Store for future model improvement

Technical Architecture
┌──────────────────────────────────────────────────────┐
│                  FRONTEND (React/Next.js)             │
│  - OAuth login flow                                   │
│  - Draft dashboard                                    │
│  - Settings page                                      │
└────────────────────┬─────────────────────────────────┘
                     │ REST API
┌────────────────────▼─────────────────────────────────┐
│              BACKEND (FastAPI)                        │
│                                                       │
│  ┌─────────────────────────────────────────────┐    │
│  │  Gmail Service                               │    │
│  │  - OAuth handling                            │    │
│  │  - Fetch emails/threads                      │    │
│  │  - Create drafts                             │    │
│  └─────────────────────────────────────────────┘    │
│                                                       │
│  ┌─────────────────────────────────────────────┐    │
│  │  Style Learner                               │    │
│  │  - Analyze sent emails                       │    │
│  │  - Extract patterns                          │    │
│  │  - Build style profile (JSON)                │    │
│  └─────────────────────────────────────────────┘    │
│                                                       │
│  ┌─────────────────────────────────────────────┐    │
│  │  Draft Generator                             │    │
│  │  - LLM API calls (Claude/GPT-4)             │    │
│  │  - Apply style constraints                   │    │
│  │  - Generate response                         │    │
│  └─────────────────────────────────────────────┘    │
│                                                       │
│  ┌─────────────────────────────────────────────┐    │
│  │  Email Processor (Background Job)            │    │
│  │  - Poll Gmail every 5 mins                   │    │
│  │  - Process new emails                        │    │
│  │  - Trigger draft generation                  │    │
│  └─────────────────────────────────────────────┘    │
│                                                       │
└────────────────────┬─────────────────────────────────┘
                     │
┌────────────────────▼─────────────────────────────────┐
│              DATABASE (PostgreSQL)                    │
│                                                       │
│  Tables:                                              │
│  - users (id, email, gmail_token, style_profile)     │
│  - emails (id, thread_id, sender, subject, body)     │
│  - drafts (id, email_id, draft_content, confidence)  │
│  - feedback (draft_id, action, edit_diff)            │
│                                                       │
└──────────────────────────────────────────────────────┘

Database Schema
sql-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    gmail_token TEXT, -- Encrypted OAuth token
    refresh_token TEXT,
    style_profile JSONB, -- Learned communication style
    created_at TIMESTAMP DEFAULT NOW(),
    last_sync TIMESTAMP
);

-- Emails table
CREATE TABLE emails (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    gmail_message_id VARCHAR(255) UNIQUE,
    thread_id VARCHAR(255),
    sender_email VARCHAR(255),
    sender_name VARCHAR(255),
    subject TEXT,
    body TEXT,
    received_at TIMESTAMP,
    is_spam BOOLEAN DEFAULT FALSE,
    processed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Drafts table
CREATE TABLE drafts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    email_id INTEGER REFERENCES emails(id),
    gmail_draft_id VARCHAR(255), -- Gmail's draft ID
    draft_content TEXT,
    confidence_score FLOAT, -- 0-1 confidence
    status VARCHAR(50), -- 'pending', 'sent', 'edited', 'deleted'
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);

-- Feedback table (for learning)
CREATE TABLE feedback (
    id SERIAL PRIMARY KEY,
    draft_id INTEGER REFERENCES drafts(id),
    action VARCHAR(50), -- 'sent_as_is', 'edited', 'deleted', 'ignored'
    edit_diff TEXT, -- What user changed (if edited)
    time_to_action INTEGER, -- Minutes until user acted
    created_at TIMESTAMP DEFAULT NOW()
);

-- Style profile structure (JSONB in users.style_profile)
{
  "avg_length": 120,
  "tone": "professional-casual",
  "greeting_patterns": ["Hi [name],", "Hey [name],"],
  "closing_patterns": ["Best,", "Thanks,", "Cheers,"],
  "emoji_frequency": 0.1,
  "exclamation_usage": 0.15,
  "common_phrases": ["let me know", "sounds good", "happy to help"],
  "formality_score": 0.6,
  "response_time_avg": 240 // minutes
}

Tech Stack
Backend:
- Python 3.11+
- FastAPI (REST API)
- SQLAlchemy (ORM)
- Alembic (database migrations)
- PostgreSQL (database)
- Celery + Redis (background jobs for email polling)
- google-api-python-client (Gmail API)
- anthropic or openai (LLM API)
Frontend:
- Next.js 14 (React framework)
- TypeScript
- Tailwind CSS + shadcn/ui (UI components)
- Zustand or React Query (state management)
DevOps:
- Docker + Docker Compose (local dev)
- Railway or Render (hosting - simple deployment)
- GitHub Actions (CI/CD)

4-Week Development Roadmap
Week 1: Foundation
Backend:

 Set up FastAPI project structure
 Configure PostgreSQL + SQLAlchemy models
 Implement Gmail OAuth 2.0 flow
 Create endpoint to fetch sent emails
 Build style learning module (basic version)

Extract greeting/closing patterns
Calculate average length
Identify common phrases



Frontend:

 Set up Next.js project
 Create login page with Gmail OAuth
 Design dashboard layout (Figma/wireframe)

Deliverable: User can log in with Gmail and see their style profile

Week 2: Email Processing & Draft Generation
Backend:

 Implement email fetching (last 7 days of inbox)
 Add spam filtering logic
 Build thread context extraction
 Integrate LLM API (Claude or GPT-4)
 Create draft generation endpoint
 Implement Gmail draft creation API

Frontend:

 Build draft list view
 Create draft preview modal
 Add "Open in Gmail" deep links

Deliverable: Generate and save drafts for new emails

Week 3: Background Processing & Dashboard
Backend:

 Set up Celery + Redis
 Create background job: poll Gmail every 5 mins
 Auto-process new emails and generate drafts
 Add confidence scoring logic
 Implement feedback tracking endpoints

Frontend:

 Complete dashboard with filters
 Add confidence score display
 Create settings page (style preferences, excluded senders)
 Implement real-time updates (polling or websockets)

Deliverable: Fully functional automated draft generation

Week 4: Refinement & Testing
Backend:

 Improve style learning (analyze more patterns)
 Add error handling & logging
 Optimize LLM prompts for better quality
 Implement rate limiting (avoid Gmail API quotas)

Frontend:

 Polish UI/UX
 Add onboarding flow
 Create stats/analytics page (drafts generated, time saved)
 Mobile responsive design

Testing:

 End-to-end testing with real Gmail accounts
 Test with different email types (questions, FYIs, requests)
 Measure draft quality with 5 beta users

Deliverable: Production-ready MVP

LLM Prompt Strategy
Style Learning Prompt (Week 1):
pythonsystem_prompt = """
Analyze the following sent emails and extract communication style patterns.
Return a JSON object with:
- avg_length: average word count
- tone: "formal", "professional", "casual", or "friendly"
- greeting_patterns: list of common greetings used
- closing_patterns: list of common closings
- common_phrases: top 10 frequently used phrases
- emoji_frequency: 0-1 score
- exclamation_usage: 0-1 score
"""

user_prompt = f"""
Sent Emails:
{emails_text}

Extract communication style patterns.
"""
Draft Generation Prompt (Week 2):
pythonsystem_prompt = f"""
You are writing an email response on behalf of the user.

User's Communication Style:
- Tone: {style['tone']}
- Average length: {style['avg_length']} words
- Greeting: {style['greeting_patterns'][0]}
- Closing: {style['closing_patterns'][0]}
- Common phrases: {', '.join(style['common_phrases'][:5])}

CRITICAL RULES:
1. Match the user's style exactly (tone, length, vocabulary)
2. Be concise - aim for {style['avg_length']} words
3. Use natural, authentic language (not corporate jargon)
4. Start with: {style['greeting_patterns'][0]}
5. End with: {style['closing_patterns'][0]}
6. If email is spam or promotional, return: "SKIP_DRAFT"
"""

user_prompt = f"""
Conversation Thread:
{thread_history}

Latest Email:
From: {sender_name} <{sender_email}>
Subject: {subject}
Body: {body}

Generate a draft reply that sounds like the user wrote it.
"""

Success Metrics (End of Month)
Technical Metrics:

✅ Successfully generates drafts for 90%+ of non-spam emails
✅ Average draft generation time < 10 seconds
✅ System uptime 95%+

Quality Metrics:

✅ 60%+ of drafts sent without major edits
✅ Average confidence score > 70%
✅ 3/5 beta users rate draft quality as "good" or "excellent"

User Experience:

✅ OAuth login works smoothly
✅ Dashboard loads in < 2 seconds
✅ Users save 20+ minutes/day on average


Risk Mitigation
RiskMitigationGmail API quota limitsImplement efficient batching, caching, respect rate limitsPoor draft qualityStart with high-confidence emails only, improve prompts iterativelyOAuth token expirationImplement automatic refresh token handlingSpam false negativesUse Gmail's spam labels + keyword filteringUser doesn't have enough sent emailsRequire minimum 50 sent emails, show warning if insufficient dataPrivacy concernsClear data usage policy, local processing option

Post-MVP: Next Steps
After the 1-month MVP, evaluate:

Is draft quality good enough? → If yes, proceed to auto-send with approval levels
Do users trust it? → If yes, add more autonomy features
What's the biggest bottleneck? → Style learning? LLM prompts? UI?

Potential Month 2 Features:

Multi-platform support (Outlook)
Advanced memory (episodic/semantic)
Recipient-specific style profiles
Smart suggestions ("This email seems urgent")


Development Environment Setup
bash# Backend
mkdir email-agent-mvp && cd email-agent-mvp
python -m venv venv
source venv/bin/activate
pip install fastapi uvicorn sqlalchemy psycopg2-binary \
    google-api-python-client anthropic python-dotenv \
    celery redis alembic

# Frontend
npx create-next-app@latest frontend --typescript --tailwind --app
cd frontend
npm install @tanstack/react-query zustand lucide-react

# Docker setup
docker-compose up -d  # PostgreSQL + Redis

Final Deliverable Structure
email-agent-mvp/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth.py          # Gmail OAuth
│   │   │   ├── emails.py        # Email endpoints
│   │   │   ├── drafts.py        # Draft management
│   │   ├── services/
│   │   │   ├── gmail_service.py
│   │   │   ├── style_learner.py
│   │   │   ├── draft_generator.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── email.py
│   │   │   ├── draft.py
│   │   ├── tasks/
│   │   │   ├── email_processor.py  # Celery tasks
│   │   ├── main.py
│   ├── alembic/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── dashboard/
│   │   │   ├── login/
│   │   ├── components/
│   │   │   ├── DraftList.tsx
│   │   │   ├── DraftPreview.tsx
│   │   ├── lib/
│   │   │   ├── api.ts
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
