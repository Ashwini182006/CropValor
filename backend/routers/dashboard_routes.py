
"""Dashboard API routes for CropValor."""

from fastapi import APIRouter, Depends

from backend.auth import get_current_user
from backend.services.dashboard_service import get_user_dashboard


router = APIRouter(
    prefix="/api",
    tags=["Dashboard"],
)


@router.get("/dashboard")
def dashboard(
    current_user: dict = Depends(get_current_user),
):
    """Get dashboard statistics for the logged-in user."""
    user_id = int(current_user["id"])

    return get_user_dashboard(user_id)
