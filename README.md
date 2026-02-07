# PostPilot

Social Media Manager Automation System — automates content creation, scheduling, and publishing across Twitter/X and LinkedIn using AI (Grok/xAI).

## Features

- **AI Content Generation** via Grok LLM — single posts, threads, cross-platform, content repurposing
- **Content Calendar** — AI-suggested multi-day content plans
- **Post Management** — save drafts, schedule, publish, delete
- **Multi-Platform** — Twitter/X and LinkedIn with platform-optimized content
- **Scheduling** — APScheduler-based post scheduling with automatic publishing
- **Analytics** — engagement metrics tracking (impressions, likes, reposts, comments, clicks)
- **Stub Mode** — Twitter/LinkedIn services work in stub mode when API keys are missing

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI + Uvicorn |
| Frontend | React (Vite) |
| Database | SQLite via SQLAlchemy async + aiosqlite |
| Scheduler | APScheduler |
| AI/LLM | Grok API (xAI) |
| Twitter | Tweepy |
| LinkedIn | REST API (httpx) |

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Grok API key (from [x.ai](https://x.ai))

### Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GROK_API_KEY

# Start the server
cd ..
uvicorn backend.app:app --reload
```

The API will be available at `http://localhost:8000`. Swagger docs at `http://localhost:8000/docs`.

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

The dashboard will be available at `http://localhost:5173`.

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROK_API_KEY` | Yes | xAI API key for content generation |
| `GROK_MODEL` | No | Model name (default: `grok-3`) |
| `TWITTER_API_KEY` | No | Twitter API key (stub mode if missing) |
| `TWITTER_API_SECRET` | No | Twitter API secret |
| `TWITTER_ACCESS_TOKEN` | No | Twitter access token |
| `TWITTER_ACCESS_SECRET` | No | Twitter access secret |
| `TWITTER_BEARER_TOKEN` | No | Twitter bearer token (for metrics) |
| `LINKEDIN_ACCESS_TOKEN` | No | LinkedIn OAuth access token (stub mode if missing) |
| `LINKEDIN_PERSON_URN` | No | LinkedIn person URN for posting |
| `DATABASE_URL` | No | Database URL (default: `sqlite+aiosqlite:///./social_media.db`) |

## API Reference

### Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |

### Content Generation
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/generate` | Generate post (twitter/linkedin/both) |
| POST | `/api/generate/thread` | Generate Twitter thread |
| POST | `/api/repurpose` | Repurpose content across platforms |
| POST | `/api/calendar/suggest` | AI content calendar suggestion |

### Post Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/posts/save` | Save post as draft |
| GET | `/api/posts` | List posts (filter: `?platform=twitter&status=draft`) |
| GET | `/api/posts/{id}` | Get single post |
| DELETE | `/api/posts/{id}` | Delete post |

### Publishing & Scheduling
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/posts/publish` | Publish post immediately |
| POST | `/api/posts/schedule` | Schedule post for later |

### Analytics
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/summary` | Aggregated analytics (filter: `?platform=twitter`) |

## Testing

```bash
# From project root, with venv activated
python -m pytest backend/tests/ -v
```

## Project Structure

```
PostPilot/
├── backend/
│   ├── app.py                     # FastAPI application with all endpoints
│   ├── requirements.txt
│   ├── .env.example
│   ├── services/
│   │   ├── grok_service.py        # Grok LLM integration
│   │   ├── twitter_service.py     # Twitter via Tweepy (stub-capable)
│   │   ├── linkedin_service.py    # LinkedIn REST API (stub-capable)
│   │   └── scheduler_service.py   # APScheduler integration
│   ├── models/
│   │   ├── database.py            # SQLAlchemy ORM models
│   │   ├── requests.py            # Pydantic request schemas
│   │   └── responses.py           # Pydantic response schemas
│   ├── database/
│   │   └── db.py                  # Async engine, session, init
│   └── tests/
│       ├── conftest.py            # Test fixtures
│       ├── test_grok.py
│       ├── test_twitter.py
│       ├── test_linkedin.py
│       └── test_api.py
└── frontend/
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── main.jsx
        ├── components/
        │   ├── Dashboard.jsx      # Tab container
        │   ├── GenerateTab.jsx    # AI content generation
        │   ├── PostsTab.jsx       # Post management
        │   ├── CalendarTab.jsx    # Content calendar
        │   └── AnalyticsTab.jsx   # Analytics dashboard
        └── styles/
            └── App.css            # Dark theme styling
```
