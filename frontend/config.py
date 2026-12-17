"""Shared frontend configuration."""

import os


API_BASE_URL = os.getenv(
    "AGRORESIDUE_API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://127.0.0.1:11434",
).rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b-instruct")
