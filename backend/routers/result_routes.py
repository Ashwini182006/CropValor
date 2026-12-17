
"""Analysis result API routes for CropValor."""

from fastapi import APIRouter, Depends, HTTPException

from backend.auth import get_current_user
from backend.services.history_service import get_user_analysis


router = APIRouter(
    prefix="/api",
    tags=["Results"],
)


@router.get("/results/{analysis_id}")
def get_analysis_result(
    analysis_id: int,
    current_user: dict = Depends(get_current_user),
):
    """Get a saved analysis result for the logged-in user."""

    user_id = int(current_user["id"])

    result = get_user_analysis(
        analysis_id=analysis_id,
        user_id=user_id,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis result not found",
        )

    return {
        "success": True,
        "analysis_id": analysis_id,
        "result": result,
    }
