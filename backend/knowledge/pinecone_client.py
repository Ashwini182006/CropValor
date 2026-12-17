
# ============================================================
# CropValor
# PINECONE KNOWLEDGE BASE CLIENT
# ============================================================

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from pinecone import Pinecone


# ============================================================
# ENVIRONMENT CONFIGURATION
# ============================================================

# Expected structure:
# Agriresuduai_Ai/
# └── backend/
#     ├── .env
#     └── knowledge/
#         └── pinecone_client.py

ENV_PATH = Path(__file__).resolve().parents[1] / ".env"

load_dotenv(dotenv_path=ENV_PATH, override=True)

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")

PINECONE_INDEX_NAME = os.getenv(
    "PINECONE_INDEX_NAME",
    "agroresidue-knowledge"
)

PINECONE_NAMESPACE = os.getenv(
    "PINECONE_NAMESPACE",
    "agro-residue"
)


# ============================================================
# CLIENT CACHE
# ============================================================

_pinecone_client = None
_pinecone_index = None


# ============================================================
# LOGGING HELPER
# ============================================================

def _log(message: str) -> None:
    """Print diagnostic messages immediately in the terminal."""
    print(f"[PINECONE] {message}", flush=True)


def _log_error(operation: str, error: Exception) -> None:
    """Print the operation and exception without exposing the API key."""
    print(
        f"[PINECONE ERROR] {operation}: "
        f"{type(error).__name__}: {error}",
        flush=True
    )


# ============================================================
# GET PINECONE CLIENT
# ============================================================

def get_pinecone_client():
    """Create and cache the Pinecone client."""

    global _pinecone_client

    if _pinecone_client is not None:
        return _pinecone_client

    if not ENV_PATH.is_file():
        _log(f".env file not found at: {ENV_PATH}")
        return None

    if not PINECONE_API_KEY:
        _log("API key not loaded. Check PINECONE_API_KEY in backend/.env.")
        return None

    try:
        _pinecone_client = Pinecone(
            api_key=PINECONE_API_KEY
        )

        _log("Client initialized successfully.")
        return _pinecone_client

    except Exception as e:
        _log_error("Client initialization failed", e)
        return None


# ============================================================
# GET PINECONE INDEX
# ============================================================

def get_pinecone_index():
    """Connect to the configured existing Pinecone index."""

    global _pinecone_index

    if _pinecone_index is not None:
        return _pinecone_index

    client = get_pinecone_client()

    if client is None:
        _log("Cannot connect to index because client is unavailable.")
        return None

    try:
        if not client.indexes.exists(PINECONE_INDEX_NAME):
            _log(f"Index does not exist: {PINECONE_INDEX_NAME}")
            return None

        _pinecone_index = client.Index(PINECONE_INDEX_NAME)

        _log(f"Connected to index: {PINECONE_INDEX_NAME}")
        _log(f"Configured namespace: {PINECONE_NAMESPACE!r}")

        return _pinecone_index

    except Exception as e:
        _log_error("Index connection failed", e)
        return None


# ============================================================
# CHECK CONNECTION
# ============================================================

def check_pinecone_connection() -> bool:
    """Verify that the configured index can be accessed."""

    client = get_pinecone_client()

    if client is None:
        return False

    try:
        if not client.indexes.exists(PINECONE_INDEX_NAME):
            _log(f"Index does not exist: {PINECONE_INDEX_NAME}")
            return False

        # Also verify that the index handle can be obtained.
        if get_pinecone_index() is None:
            return False

        _log("Connection check successful.")
        return True

    except Exception as e:
        _log_error("Connection check failed", e)
        return False


# ============================================================
# UPSERT KNOWLEDGE
# ============================================================

def upsert_knowledge(
    records: List[Dict[str, Any]],
    namespace: Optional[str] = None
) -> bool:
    """
    Insert pre-embedded knowledge records.

    Each record should contain:
    {
        "id": "unique-record-id",
        "values": [0.1, 0.2, ...],
        "metadata": {
            "crop": "Rice",
            "residue_type": "Straw",
            "pathway": "Biochar",
            "text": "Knowledge content..."
        }
    }
    """

    index = get_pinecone_index()

    if index is None:
        _log("Upsert cancelled: index unavailable.")
        return False

    if not records:
        _log("Upsert cancelled: no records supplied.")
        return False

    target_namespace = namespace or PINECONE_NAMESPACE

    try:
        index.upsert(
            vectors=records,
            namespace=target_namespace
        )

        _log(
            f"Upsert successful: {len(records)} records "
            f"into namespace {target_namespace!r}."
        )
        return True

    except Exception as e:
        _log_error("Upsert failed", e)
        return False


# ============================================================
# QUERY KNOWLEDGE
# ============================================================

def query_knowledge(
    vector: List[float],
    top_k: int = 5,
    namespace: Optional[str] = None,
    filter: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """
    Search Pinecone with an embedding vector.

    Returns a list of dictionaries containing:
    id, score and metadata.
    """

    _log("Starting knowledge query.")

    target_namespace = namespace or PINECONE_NAMESPACE

    _log(f"Index: {PINECONE_INDEX_NAME}")
    _log(f"Namespace: {target_namespace!r}")
    _log(f"Vector dimension: {len(vector) if vector is not None else 0}")
    _log(f"Top K: {top_k}")

    if vector is None or len(vector) == 0:
        _log("Query cancelled: empty embedding vector.")
        return []

    if top_k < 1:
        _log("Query cancelled: top_k must be at least 1.")
        return []

    index = get_pinecone_index()

    if index is None:
        _log("Query cancelled: index unavailable.")
        return []

    try:
        query_arguments = {
            "vector": vector,
            "top_k": top_k,
            "namespace": target_namespace,
            "include_metadata": True
        }

        if filter:
            query_arguments["filter"] = filter

        response = index.query(**query_arguments)
        raw_matches = response.matches or []

        _log(f"Raw matches returned: {len(raw_matches)}")

        results = []

        for match in raw_matches:
            metadata = getattr(match, "metadata", None) or {}
            match_id = getattr(match, "id", "") or ""
            match_score = getattr(match, "score", 0.0)

            result = {
                "id": match_id,
                "score": float(match_score or 0.0),
                "metadata": dict(metadata)
            }

            results.append(result)

            _log(
                f"Match ID: {match_id}; "
                f"score: {result['score']:.4f}; "
                f"metadata keys: {list(result['metadata'].keys())}"
            )

        if not results:
            _log(
                "No matches found. Check namespace, vector count, "
                "embedding model and uploaded records."
            )
        else:
            _log(f"Query successful: {len(results)} records retrieved.")

        return results

    except Exception as e:
        _log_error("Query failed", e)
        return []


# ============================================================
# DELETE KNOWLEDGE
# ============================================================

def delete_knowledge(
    ids: List[str],
    namespace: Optional[str] = None
) -> bool:
    """Delete records by their IDs from the selected namespace."""

    index = get_pinecone_index()

    if index is None:
        _log("Delete cancelled: index unavailable.")
        return False

    if not ids:
        _log("Delete cancelled: no record IDs supplied.")
        return False

    target_namespace = namespace or PINECONE_NAMESPACE

    try:
        index.delete(
            ids=ids,
            namespace=target_namespace
        )

        _log(
            f"Delete request sent for {len(ids)} records "
            f"in namespace {target_namespace!r}."
        )
        return True

    except Exception as e:
        _log_error("Delete failed", e)
        return False


# ============================================================
# INDEX STATISTICS
# ============================================================

def get_index_stats() -> Dict[str, Any]:
    """Return Pinecone index statistics as a dictionary."""

    index = get_pinecone_index()

    if index is None:
        _log("Cannot retrieve stats: index unavailable.")
        return {}

    try:
        stats = index.describe_index_stats()

        if hasattr(stats, "to_dict"):
            stats = stats.to_dict()

        elif not isinstance(stats, dict):
            _log(f"Unexpected stats response type: {type(stats).__name__}")
            return {"stats": str(stats)}

        _log(f"Index statistics retrieved: {stats}")
        return stats

    except Exception as e:
        _log_error("Could not retrieve index statistics", e)
        return {}


# ============================================================
# STANDALONE CONNECTION TEST
# ============================================================

if __name__ == "__main__":

    print("\n" + "=" * 60, flush=True)
    print("CropValor - PINECONE CONNECTION TEST", flush=True)
    print("=" * 60, flush=True)

    print(f".env exists: {ENV_PATH.is_file()}", flush=True)
    print(f"Index: {PINECONE_INDEX_NAME}", flush=True)
    print(f"Namespace: {PINECONE_NAMESPACE!r}", flush=True)
    print(f"API key loaded: {bool(PINECONE_API_KEY)}", flush=True)

    if check_pinecone_connection():
        print("\nConnection: SUCCESS", flush=True)
        print("\nIndex statistics:", flush=True)
        print(get_index_stats(), flush=True)
    else:
        print("\nConnection: FAILED", flush=True)
        print(
            "Check the .env path, API key, index name and permissions.",
            flush=True
        )

    print("=" * 60, flush=True)
