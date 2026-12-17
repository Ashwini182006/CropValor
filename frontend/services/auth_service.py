"""Backend data access for account authentication."""

from services.api_client import request


def signup(url, **kwargs):
    return request("POST", url, **kwargs)


def login(url, **kwargs):
    return request("POST", url, **kwargs)


def get_current_user(url, headers, timeout=15):
    return request(
        "GET",
        url,
        headers=headers,
        timeout=timeout,
    )
