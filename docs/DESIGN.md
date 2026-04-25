# Design Document — MindMosaic

## 1. Architectural overview

MindMosaic follows a classic three-tier layered architecture with a clear separation between presentation, application, and data tiers. The presentation tier is a set of static HTML pages enhanced with vanilla JavaScript and Tailwind CSS, served by the same FastAPI process that exposes the JSON API. The application tier is a FastAPI Python service organised into routers, services, and ORM models. The data tier is SQLAlchemy on top of SQLite for local development and any PostgreSQL-compatible database in production.

The decision to keep frontend and backend in a single deployable unit was deliberate: it avoids CORS gymnastics, simplifies hosting on free tiers, and makes the project easier to clone and run for portfolio reviewers.

## 2. Module decomposition

The backend is split into four packages. The `routers` package contains pure HTTP concerns — request parsing, response shaping, status codes — and delegates all business logic to services. The `services` package contains three modules: `sentiment` wraps VADER, `crisis` encapsulates the keyword-based safety layer with the canonical list of public hotlines, and `insights` houses the streak, trend, tag-impact, and observation logic. The `models` module declares the SQLAlchemy ORM tables, and `schemas` declares the Pydantic request and response shapes. Authentication helpers live in `auth.py` because they are cross-cutting concerns used by every protected router.

This separation is enforced primarily by directionality: routers depend on services, services depend on models, models depend on the database module. Nothing flows back upward, which keeps the unit-test surface small and lets services be tested without spinning up FastAPI.

## 3. Key design decisions

**SQLite for v1.** A SQLite file is sufficient for a single-user journaling deployment and removes the operational burden of running Postgres. The database URL is environment-driven, so production deployments can swap to Postgres without code changes.

**JWT in localStorage.** For a self-hostable single-user app, JWT in `localStorage` is acceptable. This trade-off is documented because in a multi-tenant production system we would prefer httpOnly cookies with CSRF protection. The token has a seven-day expiry and is regenerated on every login.

**VADER over an LLM.** A hosted LLM would yield richer sentiment, but it would also (a) require a paid API, (b) introduce a third-party data flow that violates the privacy promise, and (c) add latency. VADER runs locally, completes in milliseconds, and was specifically tuned for short social-media-style text — close enough to journal entries to be useful.

**Keyword crisis detection.** The crisis layer is a deliberately conservative phrase-list rather than a learned classifier. This is the right trade-off for a portfolio app: false positives merely surface helpful resources, while a learned model could falsely reassure or generate harmful "you seem fine" judgements. The phrase list is documented in `services/crisis.py` and is intentionally non-medical.

## 4. Data model

There are two tables. `users` carries `id`, `email` (unique), `hashed_password`, `display_name`, and `created_at`. `journal_entries` carries `id`, `user_id` (foreign key to users), `content`, `mood_score`, `tags` (denormalised comma-separated for v1; a join table is the v2 plan), four sentiment columns, a `crisis_flag` integer, and `created_at`. The `created_at` column on entries is indexed because all dashboard queries either filter or order by it.

## 5. Insights computation

The insights module is pure-Python and operates on a list of `JournalEntry` instances. The streak function bucketises entries by date and walks backward from today (or yesterday, to allow for "haven't journaled yet today" grace). The trend function buckets the last thirty days and emits per-day averages of self-rated mood and VADER compound score. The tag-impact function tokenises the tag string of each entry, groups mood scores by tag, ignores tags appearing fewer than two times, and labels each remaining tag as positive, negative, or neutral by comparing its average to the user's overall mood baseline. The observation generator produces three to four plain-language sentences referencing the highest-magnitude tag impacts and the recent trend direction.

## 6. Frontend architecture

The frontend is intentionally framework-free. Three HTML pages — `index.html`, `login.html`, `app.html` — share a common Tailwind CDN load. `auth.js` handles the register and login flows and persists the JWT in `localStorage`. `app.js` is a single IIFE that bootstraps the dashboard: it fetches journal entries and insights in parallel, renders four KPI cards, draws the mood-and-sentiment chart with Chart.js, lists tag impacts and recent entries, and toggles the crisis banner based on the insights payload. All user-supplied strings are HTML-escaped before injection.

## 7. Deployment topology

In production, the FastAPI service runs under `uvicorn` behind a reverse proxy. The static frontend is served from the same process via `StaticFiles` and a small set of route handlers that return raw HTML files for the three SPA-style pages. The database file lives on the host filesystem in development and on a managed Postgres instance in production. CI runs on every push to `main` via GitHub Actions: `ruff` for lint, `pytest` for tests. The free Render or Fly.io tier handles hosting.
