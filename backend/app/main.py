"""FastAPI application entry point."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import __version__
from .config import settings
from .database import Base, engine
from .routers import auth, insights, journal

# Create tables on startup (SQLite-friendly; for production, use Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="MindMosaic API",
    description="Privacy-first mental health journal with AI-powered insights.",
    version=__version__,
)

# CORS
origins = [o.strip() for o in settings.allowed_origins.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routers
app.include_router(auth.router)
app.include_router(journal.router)
app.include_router(insights.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "version": __version__}


# ----- Static frontend -----
FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"

if FRONTEND_DIR.exists():
    app.mount(
        "/static",
        StaticFiles(directory=FRONTEND_DIR / "static"),
        name="static",
    )

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(FRONTEND_DIR / "index.html")

    @app.get("/login", include_in_schema=False)
    def login_page():
        return FileResponse(FRONTEND_DIR / "login.html")

    @app.get("/app", include_in_schema=False)
    def app_page():
        return FileResponse(FRONTEND_DIR / "app.html")
