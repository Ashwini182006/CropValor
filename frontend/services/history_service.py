"""Backend data access for saved analyses."""

from services.api_client import request
from config import OLLAMA_MODEL, OLLAMA_URL


def get_history(url, headers, timeout=30):
    return request("GET", url, headers=headers, timeout=timeout)


def delete_analysis(url, headers, timeout=30):
    return request("DELETE", url, headers=headers, timeout=timeout)


def translate_recommendation(text):
    return request(
        "POST",
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": OLLAMA_MODEL,
            "prompt": text,
            "stream": False,
            "options": {"temperature": 0.1},
        },
        timeout=30,
    )
