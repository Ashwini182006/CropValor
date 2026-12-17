"""Shared frontend API error presentation."""

import streamlit as st

from components.error_state import show_error
from services.profile_service import response_data


def show_api_error(response, action):
    if response is None:
        show_error(f"Unable to connect to the backend while {action}.")
        return

    data = response_data(response)
    message = data.get("detail") or data.get("message")

    if isinstance(message, list):
        message = "; ".join(
            str(item.get("msg", item))
            if isinstance(item, dict)
            else str(item)
            for item in message
        )

    show_error(
        str(message)
        if message
        else f"Request failed. HTTP {response.status_code}."
    )
