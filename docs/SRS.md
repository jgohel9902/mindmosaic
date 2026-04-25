# Software Requirements Specification — MindMosaic

**Version:** 1.0
**Author:** Jenil Gohel
**Last updated:** April 2026

---

## 1. Introduction

### 1.1 Purpose
MindMosaic is a privacy-first journaling web application that helps users track their mental wellbeing, identify emotional patterns over time, and surface evidence-based crisis resources when language indicates acute distress. This document specifies functional and non-functional requirements for the v1.0 release.

### 1.2 Scope
The system supports user account creation, secure authentication, free-text journal entries with mood ratings and tags, automated sentiment analysis, pattern-detection insights (mood trends, tag impact analysis, journaling streaks), and a passive crisis-support layer that surfaces hotlines when concerning language is detected. The system is self-hostable and runs entirely on free-tier infrastructure.

### 1.3 Definitions
- **Entry:** a single dated journal record containing free text, a 1–10 mood rating, and optional comma-separated tags.
- **Sentiment compound score:** VADER's aggregate score in the range −1.0 (most negative) to +1.0 (most positive).
- **Tag impact:** the difference between the average mood for entries carrying a given tag and the user's overall mood baseline.
- **Crisis flag:** a boolean attribute set on an entry when its content matches a predefined list of phrases indicating acute distress.

### 1.4 Out of scope
The v1.0 release does not include therapist marketplaces, peer-to-peer messaging, mobile-native applications, push notifications, group support features, or any clinical diagnosis logic. The crisis layer is explicitly a signposting feature, not a clinical screening tool.

---

## 2. Overall description

### 2.1 Product perspective
MindMosaic is a self-contained full-stack web application. The backend is a Python FastAPI service backed by SQLite for development and PostgreSQL-compatible for production. The frontend is a static HTML/Tailwind/Chart.js bundle served by the same FastAPI process. There are no third-party paid integrations. Sentiment analysis runs locally through the open-source VADER library.

### 2.2 User classes
The single user class for v1.0 is the **end user**: an individual journaling for personal mental wellbeing. A future v2.0 may introduce a clinician role for shared-journal coaching workflows.

### 2.3 Operating environment
The backend runs on Python 3.11 or newer on Linux, macOS, or Windows. The frontend supports the latest two versions of Chrome, Firefox, Safari, and Edge. The application is deployable to Render's free tier, Fly.io's free allowance, or any container host.

### 2.4 Design constraints
- All third-party services and libraries must be free and have no usage caps that block normal personal use.
- User passwords must never be stored in plaintext and must be hashed with bcrypt.
- All authenticated endpoints must validate ownership of the requested resource server-side.
- The crisis-detection layer must not generate false reassurance — it surfaces resources, never makes assertions about safety.

---

## 3. Functional requirements

### FR-1 Account management
The system shall allow a user to create an account with a unique email and a password of at least eight characters. The system shall reject registration attempts using an email already in the database with HTTP 409. Passwords shall be stored as bcrypt hashes only.

### FR-2 Authentication
The system shall issue a JWT access token on successful login. Tokens shall be valid for seven days. Authenticated requests must carry the token in the Authorization header as a Bearer credential. Invalid or expired tokens shall yield HTTP 401.

### FR-3 Journal entry creation
The system shall accept a journal entry consisting of free text (1–10000 characters), a mood score (integer 1–10), and a tags string (max 500 characters). Upon creation the system shall automatically compute and persist VADER sentiment scores and a crisis flag.

### FR-4 Entry retrieval and deletion
The system shall return a paginated list of the authenticated user's entries ordered most-recent-first. Users shall be able to retrieve individual entries by id and delete their own entries. Cross-user access shall return HTTP 404.

### FR-5 Insights
The system shall produce, on demand, an insights payload containing: total entry count, current consecutive-day streak, seven-day and thirty-day mood averages, daily mood and sentiment trend points for the last thirty days, tag impact rankings, plain-language observations, and a crisis-alert boolean reflecting whether any entry from the last seven days carries a crisis flag.

### FR-6 Crisis resources
The system shall expose an unauthenticated endpoint that returns a list of crisis support resources (988 Lifeline, Crisis Text Line, IASP directory). The dashboard UI shall surface a non-dismissible banner with these resources whenever the insights endpoint reports `crisis_alert=true`.

### FR-7 Health check
The system shall expose an unauthenticated `/api/health` endpoint returning HTTP 200 with `{"status":"ok"}` for monitoring.

---

## 4. Non-functional requirements

### NFR-1 Performance
Insights computation must complete in under 200ms for a user with up to one thousand entries on a single CPU.

### NFR-2 Security
All passwords shall be hashed with bcrypt at cost factor ≥ 12. JWTs shall be signed with HS256. All authenticated routes shall enforce ownership at the database query level — never via client-supplied identifiers alone.

### NFR-3 Privacy
Entry content shall never leave the user's deployment. No third-party analytics, no telemetry, no advertising trackers. The application shall function fully offline once dependencies are installed.

### NFR-4 Accessibility
The frontend shall meet WCAG 2.1 AA contrast ratios. All form fields shall have associated labels. Keyboard-only navigation shall complete all primary user journeys.

### NFR-5 Maintainability
Test coverage shall remain above 80% for the backend services and routers. Code shall pass `ruff` linting in CI on every push. Public API contracts shall be documented in `docs/API.md`.

### NFR-6 Portability
The application shall run on any host providing Python 3.11 and a writable SQLite path, with no required external services beyond an optional PostgreSQL database for production.

---

## 5. Acceptance criteria

The release is acceptance-ready when: (a) all functional requirements above are demonstrable through the API and UI, (b) the full test suite passes in CI, (c) `ruff` reports no lint errors, (d) a fresh user can register, write their first entry, and see the insights dashboard within ninety seconds of landing on the home page, and (e) a user writing concerning language sees the crisis banner on their next dashboard load.
