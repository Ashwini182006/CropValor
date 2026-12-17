"""Backend data access for the dashboard."""

from services.api_client import request


def get_analyses(api_base_url, headers):
    return request(
        "GET",
        f"{api_base_url}/api/history",
        headers=headers,
        timeout=15,
    )


def extract_analyses(payload):
    if isinstance(payload, list):
        return payload

    if not isinstance(payload, dict):
        return []

    for key in ("data", "history", "analyses", "records", "items", "results"):
        records = payload.get(key)
        if isinstance(records, list):
            return records

    nested = payload.get("data")
    if isinstance(nested, dict):
        for key in ("history", "analyses", "records", "items", "results"):
            records = nested.get(key)
            if isinstance(records, list):
                return records

    return []


def numeric_total(analyses, key):
    total = 0.0

    for item in analyses:
        if not isinstance(item, dict):
            continue

        try:
            total += float(item.get(key) or 0)
        except (TypeError, ValueError):
            pass

    return total
