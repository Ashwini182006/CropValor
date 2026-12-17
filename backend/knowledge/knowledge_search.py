# ============================================================
# CropValor
# AGRICULTURAL KNOWLEDGE SEARCH
# Pinecone + Sentence Transformers
# ============================================================

from typing import Any, Dict, List, Optional

from sentence_transformers import SentenceTransformer

from .pinecone_client import query_knowledge


# ============================================================
# EMBEDDING MODEL
# ============================================================

# IMPORTANT:
# Pinecone index dimension = 1024
# Therefore this model must generate 1024-dimensional vectors.

EMBEDDING_MODEL_NAME = "BAAI/bge-large-en-v1.5"

PINECONE_VECTOR_DIMENSION = 1024

_embedding_model = None


# ============================================================
# GET EMBEDDING MODEL
# ============================================================

def get_embedding_model():
    """
    Load the sentence-transformer model only when required.

    BAAI/bge-large-en-v1.5 generates 1024-dimensional embeddings,
    which matches the CropValor Pinecone index.
    """

    global _embedding_model

    if _embedding_model is not None:
        return _embedding_model

    try:

        print(
            f"[KNOWLEDGE] Loading embedding model: "
            f"{EMBEDDING_MODEL_NAME}"
        )

        _embedding_model = SentenceTransformer(
            EMBEDDING_MODEL_NAME
        )

        # ----------------------------------------------------
        # Verify embedding dimension
        # ----------------------------------------------------

        dimension = _embedding_model.get_sentence_embedding_dimension()

        print(
            f"[KNOWLEDGE] Embedding model loaded successfully."
        )

        print(
            f"[KNOWLEDGE] Embedding dimension: {dimension}"
        )

        if dimension != PINECONE_VECTOR_DIMENSION:

            print(
                "[KNOWLEDGE ERROR] "
                f"Embedding dimension mismatch. "
                f"Expected {PINECONE_VECTOR_DIMENSION}, "
                f"got {dimension}."
            )

            _embedding_model = None
            return None

        print(
            "[KNOWLEDGE] Embedding dimension matches "
            "Pinecone index."
        )

        return _embedding_model

    except Exception as e:

        print(
            f"[KNOWLEDGE ERROR] "
            f"Could not load embedding model: {e}"
        )

        return None


# ============================================================
# SAFE VALUE
# ============================================================

def _safe(
    value: Any,
    default: str = "Not Available"
) -> str:
    """
    Return a safe readable value.
    """

    if value is None:
        return default

    if isinstance(value, str):

        value = value.strip()

        if not value:
            return default

        return value

    return str(value)


# ============================================================
# BUILD KNOWLEDGE SEARCH QUERY
# ============================================================

def build_knowledge_query(
    input_data: Dict[str, Any],
    decision_data: Optional[Dict[str, Any]] = None
) -> str:
    """
    Convert farmer input + selected pathway into
    a natural-language agricultural knowledge query.

    This query is embedded and searched in Pinecone.
    """

    decision_data = decision_data or {}

    crop = _safe(
        input_data.get("crop")
        or input_data.get("crop_type")
    )

    residue_type = _safe(
        input_data.get("residue_type")
    )

    quantity = _safe(
        input_data.get("quantity_kg")
    )

    moisture = _safe(
        input_data.get("moisture")
        or input_data.get("moisture_pct")
    )

    location = _safe(
        input_data.get("location")
    )

    storage = _safe(
        input_data.get("storage_available")
    )

    transport = _safe(
        input_data.get("transport_available")
    )

    equipment = _safe(
        input_data.get("equipment_available")
    )

    budget = _safe(
        input_data.get("budget_inr")
    )

    distance = _safe(
        input_data.get("distance_km")
    )

    pathway = _safe(
        decision_data.get("recommended_pathway")
        or decision_data.get("utilization")
    )

    query = f"""
Agricultural residue utilization knowledge for:

Crop: {crop}
Residue type: {residue_type}
Recommended utilization pathway: {pathway}

Residue quantity: {quantity} kg
Moisture: {moisture}%
Location: {location}

Storage available: {storage}
Transport available: {transport}
Equipment available: {equipment}

Budget: Rs. {budget}
Processing distance: {distance} km

Find practical agricultural knowledge related to:
- residue preparation
- moisture handling
- processing requirements
- equipment requirements
- storage
- transportation
- practical utilization
- expected useful output
- important precautions
- pathway-specific considerations
"""

    return query.strip()


# ============================================================
# CREATE EMBEDDING
# ============================================================

def create_embedding(text: str) -> Optional[List[float]]:
    """
    Convert text into a 1024-dimensional vector embedding.
    """

    if not text:
        return None

    model = get_embedding_model()

    if model is None:
        return None

    try:

        embedding = model.encode(
            text,
            normalize_embeddings=True
        )

        embedding = embedding.tolist()

        # ----------------------------------------------------
        # Final dimension safety check
        # ----------------------------------------------------

        if len(embedding) != PINECONE_VECTOR_DIMENSION:

            print(
                "[KNOWLEDGE ERROR] "
                f"Generated vector has {len(embedding)} dimensions. "
                f"Expected {PINECONE_VECTOR_DIMENSION}."
            )

            return None

        return embedding

    except Exception as e:

        print(
            f"[KNOWLEDGE ERROR] "
            f"Embedding generation failed: {e}"
        )

        return None


# ============================================================
# SEARCH PINECONE KNOWLEDGE
# ============================================================

def search_agricultural_knowledge(
    input_data: Dict[str, Any],
    decision_data: Optional[Dict[str, Any]] = None,
    top_k: int = 5
) -> Dict[str, Any]:
    """
    Search relevant agricultural knowledge from Pinecone.

    Returns:

    {
        "query": "...",
        "results": [...],
        "context": "...",
        "success": True/False
    }
    """

    decision_data = decision_data or {}

    # --------------------------------------------------------
    # Build search query
    # --------------------------------------------------------

    query = build_knowledge_query(
        input_data=input_data,
        decision_data=decision_data
    )

    print(
        "\n============================================================"
    )

    print(
        "[KNOWLEDGE SEARCH]"
    )

    print(
        "============================================================"
    )

    print(
        f"[KNOWLEDGE] Query:\n{query}"
    )

    # --------------------------------------------------------
    # Create embedding
    # --------------------------------------------------------

    vector = create_embedding(query)

    if not vector:

        print(
            "[KNOWLEDGE ERROR] "
            "Could not create query embedding."
        )

        return {
            "query": query,
            "results": [],
            "context": "",
            "success": False
        }

    print(
        f"[KNOWLEDGE] Query vector dimension: {len(vector)}"
    )

    # --------------------------------------------------------
    # Query Pinecone
    # --------------------------------------------------------

    try:

        results = query_knowledge(
            vector=vector,
            top_k=top_k
        )

    except Exception as e:

        print(
            f"[KNOWLEDGE ERROR] "
            f"Pinecone search failed: {e}"
        )

        return {
            "query": query,
            "results": [],
            "context": "",
            "success": False
        }

    if not results:

        print(
            "[KNOWLEDGE] No relevant knowledge found."
        )

        return {
            "query": query,
            "results": [],
            "context": "",
            "success": False
        }

    # --------------------------------------------------------
    # Build readable context
    # --------------------------------------------------------

    context_parts = []

    for index, result in enumerate(
        results,
        start=1
    ):

        metadata = result.get(
            "metadata",
            {}
        )

        score = result.get(
            "score",
            0
        )

        knowledge_text = metadata.get(
            "text",
            ""
        )

        if not knowledge_text:

            knowledge_text = metadata.get(
                "knowledge",
                ""
            )

        crop = metadata.get(
            "crop",
            ""
        )

        residue_type = metadata.get(
            "residue_type",
            ""
        )

        pathway = metadata.get(
            "pathway",
            ""
        )

        context_parts.append(
            f"""
Knowledge {index}

Relevance score: {score:.4f}
Crop: {crop}
Residue: {residue_type}
Pathway: {pathway}

Knowledge:
{knowledge_text}
""".strip()
        )

    context = "\n\n".join(
        context_parts
    )

    print(
        f"[KNOWLEDGE] Retrieved {len(results)} records."
    )

    return {
        "query": query,
        "results": results,
        "context": context,
        "success": True
    }


# ============================================================
# SIMPLE TEXT SEARCH HELPER
# ============================================================

def search_knowledge_text(
    query: str,
    top_k: int = 5
) -> Dict[str, Any]:
    """
    Search Pinecone using a direct text query.

    Useful for testing the knowledge base independently.
    """

    query = _safe(
        query,
        default=""
    )

    if not query:

        return {
            "query": "",
            "results": [],
            "context": "",
            "success": False
        }

    vector = create_embedding(
        query
    )

    if not vector:

        return {
            "query": query,
            "results": [],
            "context": "",
            "success": False
        }

    try:

        results = query_knowledge(
            vector=vector,
            top_k=top_k
        )

    except Exception as e:

        print(
            f"[KNOWLEDGE ERROR] "
            f"Pinecone search failed: {e}"
        )

        return {
            "query": query,
            "results": [],
            "context": "",
            "success": False
        }

    context_parts = []

    for index, result in enumerate(
        results,
        start=1
    ):

        metadata = result.get(
            "metadata",
            {}
        )

        text = metadata.get(
            "text",
            metadata.get(
                "knowledge",
                ""
            )
        )

        context_parts.append(
            f"Knowledge {index}: {text}"
        )

    return {
        "query": query,
        "results": results,
        "context": "\n\n".join(
            context_parts
        ),
        "success": bool(results)
    }


# ============================================================
# FORMAT KNOWLEDGE FOR LLM
# ============================================================

def format_knowledge_for_llm(
    knowledge_result: Dict[str, Any]
) -> str:
    """
    Convert Pinecone results into a clean context string
    that can later be passed to Qwen.
    """

    if not knowledge_result:
        return ""

    context = knowledge_result.get(
        "context",
        ""
    )

    if not context:
        return ""

    return (
        "The following agricultural knowledge was "
        "retrieved from the CropValor knowledge base. "
        "Use it only when relevant to the farmer's case. "
        "Do not invent facts beyond the supplied knowledge.\n\n"
        + context
    )


# ============================================================
# LOCAL TEST
# ============================================================

if __name__ == "__main__":

    print(
        "\n============================================================"
    )

    print(
        "CropValor - KNOWLEDGE SEARCH TEST"
    )

    print(
        "============================================================"
    )

    print(
        f"Embedding Model: {EMBEDDING_MODEL_NAME}"
    )

    print(
        f"Expected Dimension: {PINECONE_VECTOR_DIMENSION}"
    )

    # --------------------------------------------------------
    # Test embedding model first
    # --------------------------------------------------------

    test_text = (
        "Rice straw biochar preparation and "
        "moisture management"
    )

    test_vector = create_embedding(
        test_text
    )

    if test_vector:

        print(
            "\n[TEST] Embedding generation successful."
        )

        print(
            f"[TEST] Vector dimension: {len(test_vector)}"
        )

    else:

        print(
            "\n[TEST] Embedding generation failed."
        )

    # --------------------------------------------------------
    # Sample farmer input
    # --------------------------------------------------------

    sample_input = {

        "crop": "Rice",

        "residue_type": "Straw",

        "quantity_kg": 2000,

        "moisture": 20,

        "location": "Ahmedabad, Gujarat",

        "disposal_method": "Burning",

        "storage_available": "Yes",

        "transport_available": "Yes",

        "equipment_available": "No",

        "budget_inr": 20000,

        "distance_km": 12
    }

    sample_decision = {

        "recommended_pathway": "Biochar",

        "utilization": "Biochar",

        "decision_level": "Medium",

        "feasibility": "Medium",

        "confidence_percentage": 73
    }

    # --------------------------------------------------------
    # Pinecone knowledge search
    # --------------------------------------------------------

    result = search_agricultural_knowledge(
        input_data=sample_input,
        decision_data=sample_decision,
        top_k=5
    )

    print(
        "\n================ KNOWLEDGE RESULT ================"
    )

    print(result)

    print(
        "\n================ LLM CONTEXT ================"
    )

    print(
        format_knowledge_for_llm(result)
    )