
"""Dashboard business logic for CropValor."""

from backend.database.database import get_all_analyses


def get_user_dashboard(user_id: int) -> dict:
    """Return dashboard data for the specified user."""

    records = get_all_analyses(user_id) or []

    return {
        "success": True,
        "stats": {
            "total_analyses": len(records),
        },
        "recent_analyses": records[:5],
    }
