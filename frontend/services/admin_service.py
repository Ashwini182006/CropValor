"""Backend data access for administrator actions."""

import requests
import streamlit as st

from services.api_client import request


def api_get(api_url, endpoint, headers, timeout=30):
    try:
        response = request(
            "GET",
            f"{api_url}{endpoint}",
            headers=headers,
            timeout=timeout,
        )

        if response.status_code == 401:
            st.error("Your session has expired. Please log in again.")
            st.stop()

        if response.status_code == 403:
            st.error("Admin access was denied by the backend.")
            st.stop()

        response.raise_for_status()
        payload = response.json()

        if not isinstance(payload, dict):
            st.error("Unexpected response received from the API.")
            st.stop()

        return payload

    except requests.RequestException:
        st.error(
            "Unable to connect to the backend. "
            "Please ensure FastAPI is running and refresh the page."
        )
        st.stop()

    except ValueError:
        st.error("The backend returned an invalid response.")
        st.stop()


def api_delete_user(api_url, user_id, headers):
    try:
        response = request(
            "DELETE",
            f"{api_url}/api/admin/users/{int(user_id)}",
            headers=headers,
            timeout=30,
        )

        if response.status_code == 401:
            return False, "Your session has expired. Please log in again."

        if response.status_code == 403:
            return False, "Admin permission was denied by the backend."

        try:
            payload = response.json()
        except ValueError:
            payload = {}

        if response.ok and payload.get("success"):
            return True, payload.get(
                "message",
                "User deleted successfully.",
            )

        detail = payload.get("detail", "Unable to delete this user.")

        if isinstance(detail, dict):
            detail = detail.get("message", str(detail))

        return False, str(detail)

    except requests.RequestException:
        return False, "Backend connection failed. Please try again."
