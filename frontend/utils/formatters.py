"""Shared display formatting helpers."""

import html
from datetime import datetime, timezone


def safe_html(value):
    return html.escape(str(value or ""), quote=True)


def get_value(data, *keys, default=""):
    if not isinstance(data, dict):
        return default

    for key in keys:
        value = data.get(key)
        if value is not None and str(value).strip():
            return value

    return default


def format_date(value):
    if not value:
        return "Not available"

    try:
        if isinstance(value, (int, float)):
            parsed = datetime.fromtimestamp(value, tz=timezone.utc)
        else:
            parsed = datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            )

            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed.strftime("%d %b %Y, %I:%M %p")
    except (ValueError, TypeError, OverflowError, OSError):
        return str(value)


def item_date(item):
    return get_value(
        item,
        "created_at",
        "created_on",
        "created",
        "analysis_date",
        "date",
        "timestamp",
        default="",
    )
