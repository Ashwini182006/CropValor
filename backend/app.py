
"""Main FastAPI application for CropValor."""

from fastapi import FastAPI

from backend.config import (
    APP_NAME,
    APP_VERSION,
    APP_DESCRIPTION,
)
from backend.auth import router as auth_router
from backend.database.database import init_db

from backend.routers.health_routes import router as health_router
from backend.routers.analysis_routes import router as analysis_router
from backend.routers.history_routes import router as history_router
from backend.routers.dashboard_routes import router as dashboard_router
from backend.routers.profile_routes import router as profile_router
from backend.routers.report_routes import router as report_router
from backend.routers.admin_routes import router as admin_router
from backend.routers.result_routes import router as result_router

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
)


@app.on_event("startup")
def startup_event():
    """Initialize the analysis database when the API starts."""
    init_db()


# Health and root endpoints
app.include_router(health_router)

# Authentication endpoints
app.include_router(auth_router)

# Application endpoints
app.include_router(analysis_router)
app.include_router(history_router)
app.include_router(dashboard_router)
app.include_router(profile_router)
app.include_router(report_router)
app.include_router(admin_router)
app.include_router(result_router)

@app.get("/api/status", tags=["Health"])
def api_status():
    """Return a simple API status response."""
    return {
        "message": "CropValor API is running",
        "version": APP_VERSION,
        "status": "OK",
    }
