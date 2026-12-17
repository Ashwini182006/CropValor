"""Profile business logic for CropValor."""

from contextlib import closing

from backend.auth import connect_db as connect_auth_db


# ============================================================
# GET USER PROFILE
# ============================================================

def get_user_profile(user_id: int) -> dict | None:
    """Fetch one user's public profile."""

    with closing(connect_auth_db()) as conn:
        row = conn.execute(
            """
            SELECT id, name, email, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()

    return dict(row) if row is not None else None


# ============================================================
# UPDATE USER NAME ONLY
# ============================================================

def update_user_profile(
    user_id: int,
    name: str,
) -> dict | None:
    """Update only the user's name."""

    name = name.strip()

    if len(name) < 2:
        raise ValueError("Name must contain at least 2 characters.")

    if len(name) > 100:
        raise ValueError("Name cannot exceed 100 characters.")

    with closing(connect_auth_db()) as conn:
        with conn:
            cursor = conn.execute(
                """
                UPDATE users
                SET name = ?
                WHERE id = ?
                """,
                (name, user_id),
            )

            if cursor.rowcount == 0:
                return None

            row = conn.execute(
                """
                SELECT id, name, email, created_at
                FROM users
                WHERE id = ?
                """,
                (user_id,),
            ).fetchone()

    return dict(row) if row is not None else None


# ============================================================
# GET USER PROFILE PHOTO
# ============================================================

def get_user_profile_photo(user_id: int) -> dict | None:
    """Fetch the specified user's profile photo."""

    with closing(connect_auth_db()) as conn:
        row = conn.execute(
            """
            SELECT profile_photo, profile_photo_type
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()

    if row is None:
        return None

    return {
        "photo": row["profile_photo"],
        "content_type": row["profile_photo_type"],
    }


# ============================================================
# SAVE / UPDATE USER PROFILE PHOTO
# ============================================================

def update_user_profile_photo(
    user_id: int,
    photo_bytes: bytes,
    content_type: str,
) -> bool:
    """Save a validated profile photo."""

    if not isinstance(photo_bytes, bytes) or not photo_bytes:
        raise ValueError("A valid, non-empty photo is required.")

    if content_type not in {
        "image/jpeg",
        "image/png",
        "image/webp",
    }:
        raise ValueError("Unsupported profile photo type.")

    with closing(connect_auth_db()) as conn:
        with conn:
            cursor = conn.execute(
                """
                UPDATE users
                SET profile_photo = ?,
                    profile_photo_type = ?
                WHERE id = ?
                """,
                (photo_bytes, content_type, user_id),
            )

            return cursor.rowcount > 0


# ============================================================
# DELETE USER PROFILE PHOTO
# ============================================================

def delete_user_profile_photo(user_id: int) -> bool:
    """Remove the specified user's profile photo."""

    with closing(connect_auth_db()) as conn:
        with conn:
            cursor = conn.execute(
                """
                UPDATE users
                SET profile_photo = NULL,
                    profile_photo_type = NULL
                WHERE id = ?
                """,
                (user_id,),
            )

            return cursor.rowcount > 0


# ============================================================
# DELETE USER ACCOUNT
# ============================================================

def delete_user_account(user_id: int) -> bool:
    """Delete one account and its owned analyses in one transaction.

    Analysis detail tables cascade from ``analyses``. The analyses table
    itself does not cascade from ``users``, so remove its rows first. The
    profile photo is stored on the user row and is removed with that row.
    """

    with closing(connect_auth_db()) as conn:
        with conn:
            exists = conn.execute(
                "SELECT 1 FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
            if exists is None:
                return False

            conn.execute(
                "DELETE FROM analyses WHERE user_id = ?",
                (user_id,),
            )
            cursor = conn.execute(
                "DELETE FROM users WHERE id = ?",
                (user_id,),
            )
            return cursor.rowcount > 0
