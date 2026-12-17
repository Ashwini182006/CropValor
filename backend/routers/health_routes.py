
"""Health check routes for CropValor."""

from fastapi import APIRouter

from backend.config import APP_VERSION


router = APIRouter(tags=["Health"])


@router.get("/")
def home():
    """Check the main API endpoint."""
    return {
        "message": "CropValor API is running",
        "version": APP_VERSION,
        "status": "OK",
    }


@router.get("/health")
def health_check():
    """Check whether the backend is running."""
    return {
        "status": "healthy",
        "message": "CropValor backend is running",
    }
