"""Shared authentication session helpers."""

AUTH_SESSION_KEYS = (
    "access_token",
    "token",
    "auth_token",
    "user",
    "logged_in",
    "analysis_id",
    "analysis_response",
    "analysis_result",
)


def get_access_token(session_state):
    return (
        session_state.get("access_token")
        or session_state.get("token")
        or session_state.get("auth_token")
    )


def clear_auth_session(session_state):
    for key in AUTH_SESSION_KEYS:
        session_state.pop(key, None)
