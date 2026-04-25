# 🧩 MindMosaic

> A privacy-first mental health journal that helps you see the patterns in your emotional life.

[![CI](https://github.com/jgohel9902/mindmosaic/actions/workflows/ci.yml/badge.svg)](https://github.com/jgohel9902/mindmosaic/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com/)

MindMosaic is a self-hostable web journal with built-in sentiment analysis, mood tracking, tag-impact pattern detection, journaling streaks, and a passive crisis-resource layer. **Zero paid APIs, zero third-party trackers, zero data leaves your deployment.**

---

## ✨ Features

- 📝 **Daily journaling** with mood ratings (1–10), free text, and custom tags
- 🤖 **Automatic sentiment analysis** via VADER (free, offline, MIT-licensed)
- 📊 **Pattern detection** — tag impacts, mood trends, journaling streaks
- 💡 **Plain-language observations** generated from your last 30 days
- 🚨 **Crisis resource layer** that surfaces 988 / Crisis Text Line / IASP when concerning language is detected
- 🔒 **Privacy-first** — bcrypt-hashed passwords, JWT auth, no analytics, no telemetry
- 📱 **Responsive UI** built with Tailwind + Chart.js (no build step)
- 🐍 **Modern Python** — FastAPI, SQLAlchemy 2.x, Pydantic v2

## 🛠️ Tech stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2, Pydantic v2 |
| Database | SQLite (dev) · PostgreSQL (prod) |
| Auth | bcrypt + JWT (HS256, python-jose) |
| Sentiment | VADER (vaderSentiment) |
| Frontend | HTML, Tailwind CSS (CDN), vanilla JS, Chart.js |
| Tests | pytest + httpx TestClient |
| Lint | ruff |
| CI | GitHub Actions (Python 3.11 + 3.12 matrix) + CodeQL |
| Deploy | Render free tier (or any Procfile host) |

## 🚀 Quickstart

```bash
# Clone
git clone https://github.com/jgohel9902/mindmosaic.git
cd mindmosaic

# Install
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt

# Run
uvicorn app.main:app --reload --app-dir backend
```

Open http://localhost:8000 — register a user, write your first entry, watch the dashboard light up.

Interactive API docs are auto-generated at http://localhost:8000/docs.

## 🧪 Tests

```bash
pytest                    # full suite
pytest -v                 # verbose
pytest tests/test_journal.py::test_crisis_flag_set_when_language_present  # one test
```

The suite covers auth, journal CRUD with cross-user isolation, sentiment analysis, crisis detection, the insights engine (streaks, trends, tag impacts), and public health endpoints.

## 📁 Project layout

```
mindmosaic/
├── backend/
│   └── app/
│       ├── main.py              # FastAPI entry point
│       ├── config.py            # Env-driven settings
│       ├── database.py          # SQLAlchemy engine + session
│       ├── models.py            # ORM tables
│       ├── schemas.py           # Pydantic request/response shapes
│       ├── auth.py              # bcrypt + JWT helpers
│       ├── routers/             # HTTP layer (auth, journal, insights)
│       └── services/            # Pure business logic (sentiment, crisis, insights)
├── frontend/
│   ├── index.html               # Landing
│   ├── login.html               # Auth
│   ├── app.html                 # Dashboard
│   └── static/                  # CSS + JS
├── tests/                       # pytest test suite
├── docs/                        # SRS, design, architecture, API, user guide, testing
├── .github/workflows/           # CI + CodeQL
├── render.yaml                  # Free-tier deploy config
└── Procfile
```

## 📚 Documentation

- [`docs/SRS.md`](docs/SRS.md) — Software Requirements Specification
- [`docs/DESIGN.md`](docs/DESIGN.md) — Design rationale and module decomposition
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — System diagram and tech-stack rationale
- [`docs/API.md`](docs/API.md) — REST API reference
- [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) — End-user guide
- [`docs/TESTING.md`](docs/TESTING.md) — Testing strategy
- [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) — Contribution guidelines

## 🌍 Deployment

Push to GitHub, then on [Render](https://render.com): **New → Blueprint → connect this repo**. The included `render.yaml` provisions a free Python web service with a generated `SECRET_KEY`. The first deploy takes about 90 seconds.

For Fly.io, Railway, or any container host, use the included `Procfile`.

## ⚠️ Important note on crisis detection

The crisis-detection layer is intentionally a conservative phrase list — not a clinical screener and not a learned classifier. It exists only to surface verified public hotlines when concerning language appears. **MindMosaic is not a substitute for professional mental health care.** If you're in distress, please contact a licensed professional or one of the resources surfaced in the app:

- **US:** [988 Suicide & Crisis Lifeline](https://988lifeline.org/) — call or text 988
- **US/UK/CA/IE:** [Crisis Text Line](https://www.crisistextline.org/) — text HOME to 741741
- **International:** [IASP helpline directory](https://www.iasp.info/resources/Crisis_Centres/)

## 📜 License

MIT — see [LICENSE](LICENSE). Built with care by [Jenil Gohel](https://github.com/jgohel9902).

