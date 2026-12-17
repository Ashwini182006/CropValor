"""Backend data access for new residue analyses."""

from services.api_client import request


def submit_analysis(url, input_data, headers):
    return request(
        "POST",
        url,
        json=input_data,
        headers=headers,
        timeout=(10, 360),
    )
