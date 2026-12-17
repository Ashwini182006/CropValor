"""Single source of profile and profile-photo API routes."""

import base64
import sqlite3

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from backend.auth import get_current_user
from backend.schemas.user import UpdateProfileData, ProfilePhotoResponse
from backend.services.profile_service import (
    get_user_profile,
    update_user_profile,
    get_user_profile_photo,
    update_user_profile_photo,
    delete_user_profile_photo,
    delete_user_account,
)

router = APIRouter(prefix="/api", tags=["Profile"])

MAX_PHOTO_SIZE = 2 * 1024 * 1024


# ============================================================
# GET PROFILE
# GET /api/profile
# GET /api/auth/profile (legacy URL)
# ============================================================

@router.get("/profile")
@router.get("/auth/profile", include_in_schema=False)
def read_profile(
    current_user: dict = Depends(get_current_user),
):
    profile = get_user_profile(int(current_user["id"]))

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="User profile not found.",
        )

    return {
        "success": True,
        "data": profile,
    }


# ============================================================
# UPDATE NAME ONLY
# PUT /api/profile
# PUT /api/auth/profile (legacy URL)
# ============================================================

@router.put("/profile")
@router.put("/auth/profile", include_in_schema=False)
def edit_profile(
    data: UpdateProfileData,
    current_user: dict = Depends(get_current_user),
):
    try:
        profile = update_user_profile(
            int(current_user["id"]),
            data.name,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="User profile not found.",
        )

    return {
        "success": True,
        "message": "Name updated successfully.",
        "user": profile,
        "data": profile,
    }


# ============================================================
# DELETE AUTHENTICATED USER ACCOUNT
# DELETE /api/profile
# ============================================================

@router.delete("/profile")
def remove_account(
    current_user: dict = Depends(get_current_user),
):
    """Delete only the account identified by the verified bearer token."""

    try:
        deleted = delete_user_account(int(current_user["id"]))
    except sqlite3.Error as error:
        raise HTTPException(
            status_code=500,
            detail="Account deletion failed. Please try again.",
        ) from error

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="User account not found.",
        )

    return {
        "success": True,
        "message": "Account and associated data deleted successfully.",
    }


# ============================================================
# GET PROFILE PHOTO
# ============================================================

@router.get(
    "/profile-photo",
    response_model=ProfilePhotoResponse,
)
@router.get(
    "/auth/profile-photo",
    response_model=ProfilePhotoResponse,
    include_in_schema=False,
)
def read_profile_photo(
    current_user: dict = Depends(get_current_user),
):
    photo = get_user_profile_photo(int(current_user["id"]))

    if photo is None:
        raise HTTPException(
            status_code=404,
            detail="User account not found.",
        )

    photo_bytes = photo.get("photo")

    encoded_photo = (
        base64.b64encode(photo_bytes).decode("ascii")
        if photo_bytes
        else None
    )

    return {
        "success": True,
        "photo": encoded_photo,
        "content_type": photo.get("content_type"),
    }


# ============================================================
# UPLOAD / REPLACE PROFILE PHOTO
# ============================================================

@router.post("/profile-photo")
@router.post("/auth/profile-photo", include_in_schema=False)
async def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    try:
        photo_bytes = await file.read(MAX_PHOTO_SIZE + 1)

        if not photo_bytes:
            raise HTTPException(
                status_code=400,
                detail="Please select an image.",
            )

        if len(photo_bytes) > MAX_PHOTO_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Image size must not exceed 2 MB.",
            )

        try:
            saved = update_user_profile_photo(
                int(current_user["id"]),
                photo_bytes,
                file.content_type or "",
            )
        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error),
            ) from error

        if not saved:
            raise HTTPException(
                status_code=404,
                detail="User account not found.",
            )

    finally:
        await file.close()

    return {
        "success": True,
        "message": "Profile photo uploaded successfully.",
    }


# ============================================================
# DELETE PROFILE PHOTO
# ============================================================

@router.delete("/profile-photo")
@router.delete("/auth/profile-photo", include_in_schema=False)
def remove_profile_photo(
    current_user: dict = Depends(get_current_user),
):
    deleted = delete_user_profile_photo(
        int(current_user["id"])
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="User account not found.",
        )

    return {
        "success": True,
        "message": "Profile photo removed successfully.",
    }

