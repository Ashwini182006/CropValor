
"""Report and download API routes for CropValor."""

from fastapi import APIRouter, Depends, HTTPException

from backend.auth import get_current_user
from backend.services.history_service import (
    get_user_history,
    get_user_analysis,
)


router = APIRouter(
    prefix="/api",
    tags=["Reports"],
)


@router.get("/report")
def get_reports(
    current_user: dict = Depends(get_current_user),
):
    """Get report data for the logged-in user's analyses."""
    user_id = int(current_user["id"])
    reports = get_user_history(user_id)

    return {
        "success": True,
        "count": len(reports),
        "data": reports,
    }


@router.get("/report/{analysis_id}")
def get_report(
    analysis_id: int,
    current_user: dict = Depends(get_current_user),
):
    """Get one analysis report belonging to the logged-in user."""
    user_id = int(current_user["id"])
    report = get_user_analysis(analysis_id, user_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Report not found",
        )

    return {
        "success": True,
        "data": report,
    }
