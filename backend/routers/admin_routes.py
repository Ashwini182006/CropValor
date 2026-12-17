
"""Admin API routes for CropValor."""

from fastapi import APIRouter, Depends, HTTPException

from backend.auth import require_admin
from backend.services.admin_service import (
    get_admin_stats,
    get_all_users,
    delete_user,
    get_all_admin_analyses,
    get_user_analyses,
)

router = APIRouter(
    prefix="/api",
    tags=["Admin"],
)


@router.get("/admin/stats")
def admin_stats(
    admin: dict = Depends(require_admin),
):
    """Get overall admin dashboard statistics."""
    return get_admin_stats()


@router.get("/admin/users")
def admin_users(
    admin: dict = Depends(require_admin),
):
    """Get the registered users list."""
    return get_all_users()


@router.delete("/admin/users/{user_id}")
def remove_user(
    user_id: int,
    admin: dict = Depends(require_admin),
):
    """Delete a regular user and their analyses."""
    result = delete_user(user_id)

    if not result.get("success", False):
        raise HTTPException(
            status_code=result.get("status_code", 400),
            detail=result.get("message", "Unable to delete user"),
        )

    return result


@router.get("/admin/analyses")
def admin_analyses(
    admin: dict = Depends(require_admin),
):
    """Get all analyses for admin review."""
    return get_all_admin_analyses()


@router.get("/admin/users/{user_id}/analyses")
def admin_user_analyses(
    user_id: int,
    admin: dict = Depends(require_admin),
):
    """Get a specific user's details and analyses."""
    result = get_user_analyses(user_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return result
