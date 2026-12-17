"""Backend data access for report generation."""

from services.api_client import request


def get_history(url, headers, timeout=20):
    return request(
        "GET",
        url,
        headers=headers,
        timeout=timeout,
    )
