
"""Business logic for analysis history in CropValor."""

from backend.database.database import (
    get_all_analyses,
    get_analysis,
    delete_analysis,
)


def get_user_history(user_id: int):
    """Return analyses belonging to the logged-in user."""
    return get_all_analyses(user_id)


def get_user_analysis(analysis_id: int, user_id: int):
    """Return one analysis belonging to the logged-in user."""
    return get_analysis(analysis_id, user_id)


def delete_user_analysis(analysis_id: int, user_id: int):
    """Delete an analysis only if it belongs to the logged-in user."""
    return delete_analysis(analysis_id, user_id)
