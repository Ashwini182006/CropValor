"""HTTP client shared by frontend services."""

import requests


def request(method, url, **kwargs):
    """Send an HTTP request and preserve requests' response/error semantics."""
    return requests.request(method, url, **kwargs)
