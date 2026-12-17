
"""Analysis history API routes for CropValor."""

from fastapi import APIRouter, Depends, HTTPException

from backend.auth import get_current_user
from backend.services.history_service import (
    get_user_history,
    get_user_analysis,
    delete_user_analysis,
)

router = APIRouter(
    prefix="/api",
    tags=["History"],
)


@router.get("/history")
def read_history(
    current_user: dict = Depends(get_current_user),
):
    """Get analysis history for the logged-in user."""
    user_id = int(current_user["id"])
    analyses = get_user_history(user_id)

    return {
        "success": True,
        "count": len(analyses),
        "data": analyses,
    }


@router.get("/history/{analysis_id}")
def read_analysis(
    analysis_id: int,
    current_user: dict = Depends(get_current_user),
):
    """Get one analysis belonging to the logged-in user."""
    user_id = int(current_user["id"])
    analysis = get_user_analysis(analysis_id, user_id)

    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found",
        )

    return {
        "success": True,
        "data": analysis,
    }


@router.delete("/history/{analysis_id}")
def remove_analysis(
    analysis_id: int,
    current_user: dict = Depends(get_current_user),
):
    """Delete an analysis belonging to the logged-in user."""
    user_id = int(current_user["id"])
    deleted = delete_user_analysis(analysis_id, user_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found or you do not have permission to delete it",
        )

    return {
        "success": True,
        "message": "Analysis deleted successfully",
    }
