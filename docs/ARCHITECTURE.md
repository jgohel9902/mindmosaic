# Architecture — MindMosaic

## System diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              Browser                                     │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────────────┐    │
│  │  index.html     │ │  login.html     │ │  app.html               │    │
│  │  (landing)      │ │  (auth)         │ │  (dashboard)            │    │
│  │                 │ │                 │ │                         │    │
│  │  Tailwind CDN   │ │  auth.js        │ │  app.js  +  Chart.js    │    │
│  └─────────────────┘ └─────────────────┘ └─────────────────────────┘    │
│                              │                       │                   │
│                              │       JWT in localStorage                 │
│                              ▼                       ▼                   │
└─────────────────────────────────────────────────────────────────────────┘
                                       │
                            HTTPS / JSON over fetch()
                                       │
┌─────────────────────────────────────────────────────────────────────────┐
│                         FastAPI (uvicorn)                                │
│                                                                          │
│  ┌────────────────────────────  Routers  ────────────────────────────┐  │
│  │  /api/auth   /api/journal   /api/insights   /api/health           │  │
│  └─────────┬──────────────┬──────────────────┬────────────┬──────────┘  │
│            │              │                  │            │             │
│            ▼              ▼                  ▼            ▼             │
│  ┌────────────────────────────  Services  ───────────────────────────┐  │
│  │  auth (bcrypt+JWT)   sentiment (VADER)   crisis (keywords)        │  │
│  │                       insights (streaks/trends/tag impact)        │  │
│  └─────────────────────────────┬─────────────────────────────────────┘  │
│                                ▼                                         │
│  ┌────────────────────────────  ORM  ────────────────────────────────┐  │
│  │  SQLAlchemy 2.x   models.User   models.JournalEntry              │  │
│  └─────────────────────────────┬─────────────────────────────────────┘  │
└────────────────────────────────┼─────────────────────────────────────────┘
                                 ▼
                  ┌─────────────────────────────┐
                  │  SQLite  (dev)              │
                  │  PostgreSQL  (prod)         │
                  └─────────────────────────────┘
```

## Request flow — "create journal entry"

```
User clicks "Save entry" on /app
  │
  ▼
app.js  POST /api/journal  with JWT
  │
  ▼
FastAPI middleware verifies JWT, resolves User
  │
  ▼
journal.create_entry()
  │
  ├──► sentiment.analyze(content)         → compound, pos, neg, neu
  ├──► crisis.contains_crisis_language()  → 0 or 1
  │
  ▼
db.add(entry)  ;  db.commit()
  │
  ▼
return JournalOut JSON
  │
  ▼
app.js refreshes /api/journal and /api/insights → re-renders dashboard
```

## Component responsibilities

| Component | Responsibility | Does NOT do |
|-----------|---------------|-------------|
| Routers | HTTP parsing, auth dependency, status codes | Business logic |
| Services | Pure business logic, no HTTP awareness | Database session management |
| Models | ORM table definitions and relationships | Validation logic |
| Schemas | Request/response shape + field validation | Persistence |
| Auth helper | Password hashing, JWT issue/verify | Route handlers |

## Tech stack

| Layer | Choice | Why |
|-------|--------|-----|
| Web framework | FastAPI 0.115 | Auto-generated OpenAPI docs, async-ready, Pydantic v2 native |
| ORM | SQLAlchemy 2.x | Mature, dialect-portable, typed `Mapped[]` API |
| Auth | bcrypt + python-jose | Standard primitives, no rolling-our-own crypto |
| Sentiment | VADER 3.3.2 | Free, offline, MIT-licensed, tuned for short social text |
| Frontend CSS | Tailwind 3 (CDN) | Zero build step, ships fast |
| Charts | Chart.js 4 (CDN) | Lightweight, no React dependency |
| Tests | pytest + httpx TestClient | Industry-standard FastAPI testing pattern |
| Lint | ruff | Fast, replaces flake8/black/isort in one binary |
| CI | GitHub Actions | Free for public repos, native to GitHub |
| Host | Render free tier | Always-on free Python service, free Postgres add-on |

## Security model

Authentication is the only access control. There are no roles or admin levels in v1. Every protected route resolves the current `User` from the JWT and filters the SQL query by `user_id` so that even a forged or guessed entry id cannot expose another user's data. Passwords are bcrypt-hashed at the framework default cost (≥ 12). The JWT secret is read from the `SECRET_KEY` environment variable; the default `change-me-in-production` value will refuse to start in production environments (a TODO for v1.1 is to enforce this at boot).

## Scalability path

The current single-process SQLite setup serves a single user at low cost. The migration path to a multi-user deployment is to swap `DATABASE_URL` to Postgres, run multiple uvicorn workers behind a load balancer, and move JWT signing to RS256 with a rotated key set. The insights computation is in-memory and pure-Python; for users with tens of thousands of entries we would precompute daily aggregates in a materialised view or a small daily job.
