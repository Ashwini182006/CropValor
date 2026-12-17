"""Backend operations for the user's profile and activity."""

import base64

import requests

from services.api_client import request
from utils.formatters import get_value


def api_request(method, url, headers, **kwargs):
    try:
        return request(
            method,
            url,
            headers=headers,
            timeout=20,
            **kwargs,
        )
    except requests.RequestException:
        return None


def response_data(response):
    if response is None:
        return {}

    try:
        data = response.json()
        return data if isinstance(data, dict) else {}
    except (ValueError, TypeError):
        return {}


def load_profile(profile_url, headers, session_user):
    response = api_request("GET", profile_url, headers)

    if response is None or not response.ok:
        return dict(session_user) if isinstance(session_user, dict) else {}

    data = response_data(response)

    if isinstance(data.get("user"), dict):
        data = data["user"]

    return data


def load_history(history_url, headers):
    response = api_request("GET", history_url, headers)

    if response is None or not response.ok:
        return []

    try:
        data = response.json()
    except (ValueError, TypeError):
        return []

    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in (
            "history",
            "analyses",
            "records",
            "items",
            "results",
        ):
            if isinstance(data.get(key), list):
                return data[key]

        nested = data.get("data")

        if isinstance(nested, list):
            return nested

        if isinstance(nested, dict):
            for key in ("history", "analyses", "records", "items"):
                if isinstance(nested.get(key), list):
                    return nested[key]

    return []


def load_photo(photo_url, headers):
    response = api_request("GET", photo_url, headers)

    if response is None or not response.ok:
        return None

    content_type = response.headers.get("content-type", "").lower()

    if content_type.startswith("image/"):
        return response.content

    data = response_data(response)
    encoded = get_value(
        data,
        "photo_base64",
        "image_base64",
        "photo",
        "image",
        default="",
    )

    if encoded:
        try:
            if encoded.startswith("data:image"):
                encoded = encoded.split(",", 1)[1]

            return base64.b64decode(encoded)
        except (ValueError, TypeError):
            return None

    return None
