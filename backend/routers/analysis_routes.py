
"""Analysis API routes for CropValor."""

import traceback

from fastapi import APIRouter, Depends, HTTPException

from backend.auth import get_current_user
from backend.schemas.analysis_schema import ResidueInput
from backend.services.analysis_service import run_analysis


router = APIRouter(
    prefix="/api",
    tags=["Analysis"],
)


@router.post("/analyze")
def analyze(
    data: ResidueInput,
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = int(current_user["id"])
        input_data = data.model_dump()

        return run_analysis(
            input_data=input_data,
            user_id=user_id,
        )

    except HTTPException:
        raise

    except Exception as error:
        print("\n[ERROR in /api/analyze]")
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail={
                "message": "Analysis failed",
                "error": str(error),
            },
        ) from error
