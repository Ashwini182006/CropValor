# ============================================================
# CropValor
# PINECONE KNOWLEDGE UPLOAD SCRIPT
# knowledge_data.json → BGE Embeddings → Pinecone
# ============================================================

import json
from pathlib import Path

from .knowledge_search import (
    create_embedding,
    EMBEDDING_MODEL_NAME,
    PINECONE_VECTOR_DIMENSION,
)

from .pinecone_client import (
    upsert_knowledge,
    get_index_stats,
    PINECONE_NAMESPACE,
    PINECONE_INDEX_NAME,
)


# ============================================================
# PATH
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "knowledge_data.json"


# ============================================================
# LOAD JSON DATA
# ============================================================

def load_knowledge_data():

    if not DATA_FILE.exists():

        print(
            f"[ERROR] Knowledge file not found:\n"
            f"{DATA_FILE}"
        )

        return []

    try:

        with open(
            DATA_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if not isinstance(data, list):

            print(
                "[ERROR] knowledge_data.json "
                "must contain a JSON list."
            )

            return []

        print(
            f"[KNOWLEDGE] Loaded {len(data)} records."
        )

        return data

    except Exception as e:

        print(
            f"[ERROR] Could not load knowledge_data.json: {e}"
        )

        return []


# ============================================================
# BUILD TEXT FOR EMBEDDING
# ============================================================

def build_embedding_text(record):

    return f"""
Agricultural residue utilization knowledge.

Crop: {record.get("crop", "")}

Residue type: {record.get("residue_type", "")}

Utilization pathway: {record.get("pathway", "")}

Title: {record.get("title", "")}

Knowledge:
{record.get("text", "")}

Preparation:
{record.get("preparation", "")}

Moisture consideration:
{record.get("moisture_consideration", "")}

Equipment requirements:
{record.get("equipment", "")}

Storage:
{record.get("storage", "")}

Precautions:
{record.get("precautions", "")}

Expected output:
{record.get("expected_output", "")}
""".strip()


# ============================================================
# CREATE PINECONE RECORD
# ============================================================

def create_pinecone_record(record):

    record_id = str(
        record.get("id", "")
    ).strip()

    if not record_id:

        print(
            "[WARNING] Record skipped because ID is missing."
        )

        return None

    # --------------------------------------------------------
    # Text used for semantic embedding
    # --------------------------------------------------------

    embedding_text = build_embedding_text(record)

    # --------------------------------------------------------
    # Generate 1024-dimensional embedding
    # --------------------------------------------------------

    vector = create_embedding(
        embedding_text
    )

    if not vector:

        print(
            f"[WARNING] Embedding failed for: {record_id}"
        )

        return None

    # --------------------------------------------------------
    # Dimension validation
    # --------------------------------------------------------

    if len(vector) != PINECONE_VECTOR_DIMENSION:

        print(
            f"[ERROR] Wrong vector dimension for "
            f"{record_id}: {len(vector)}"
        )

        return None

    # --------------------------------------------------------
    # Metadata
    # --------------------------------------------------------

    metadata = {
        "crop": str(
            record.get("crop", "")
        ),

        "residue_type": str(
            record.get("residue_type", "")
        ),

        "pathway": str(
            record.get("pathway", "")
        ),

        "title": str(
            record.get("title", "")
        ),

        "text": str(
            record.get("text", "")
        ),

        "preparation": str(
            record.get("preparation", "")
        ),

        "moisture_consideration": str(
            record.get("moisture_consideration", "")
        ),

        "equipment": str(
            record.get("equipment", "")
        ),

        "storage": str(
            record.get("storage", "")
        ),

        "precautions": str(
            record.get("precautions", "")
        ),

        "expected_output": str(
            record.get("expected_output", "")
        ),
    }

    return {
        "id": record_id,
        "values": vector,
        "metadata": metadata,
    }


# ============================================================
# UPLOAD KNOWLEDGE
# ============================================================

def upload_knowledge():

    print("\n")
    print("=" * 60)
    print("CropValor - KNOWLEDGE UPLOAD")
    print("=" * 60)

    print(
        f"\n[PINECONE] Index: "
        f"{PINECONE_INDEX_NAME}"
    )

    print(
        f"[PINECONE] Namespace: "
        f"{PINECONE_NAMESPACE}"
    )

    print(
        f"[EMBEDDING] Model: "
        f"{EMBEDDING_MODEL_NAME}"
    )

    print(
        f"[EMBEDDING] Dimension: "
        f"{PINECONE_VECTOR_DIMENSION}"
    )

    # --------------------------------------------------------
    # Load knowledge data
    # --------------------------------------------------------

    knowledge_data = load_knowledge_data()

    if not knowledge_data:

        print(
            "\n[ERROR] No knowledge records found."
        )

        return False

    # --------------------------------------------------------
    # Create vectors
    # --------------------------------------------------------

    pinecone_records = []

    print(
        "\n[KNOWLEDGE] Creating embeddings..."
    )

    for index, record in enumerate(
        knowledge_data,
        start=1
    ):

        record_id = record.get(
            "id",
            f"record-{index}"
        )

        print(
            f"[{index}/{len(knowledge_data)}] "
            f"Processing: {record_id}"
        )

        try:

            pinecone_record = create_pinecone_record(
                record
            )

            if pinecone_record:

                pinecone_records.append(
                    pinecone_record
                )

                print(
                    "    ✓ Embedding created"
                )

            else:

                print(
                    "    ✗ Record skipped"
                )

        except Exception as e:

            print(
                f"    ✗ Error: {e}"
            )

    # --------------------------------------------------------
    # Check records
    # --------------------------------------------------------

    if not pinecone_records:

        print(
            "\n[ERROR] No valid vectors created."
        )

        return False

    print(
        f"\n[KNOWLEDGE] "
        f"Successfully created "
        f"{len(pinecone_records)} vectors."
    )

    # --------------------------------------------------------
    # Upload to Pinecone
    # --------------------------------------------------------

    print(
        "\n[PINECONE] Uploading vectors..."
    )

    success = upsert_knowledge(
        pinecone_records,
        namespace=PINECONE_NAMESPACE
    )

    if not success:

        print(
            "\n[ERROR] Pinecone upload failed."
        )

        return False

    # --------------------------------------------------------
    # Verify upload
    # --------------------------------------------------------

    print(
        "\n[PINECONE] Checking index statistics..."
    )

    stats = get_index_stats()

    print(
        "\n[PINECONE] Index statistics:"
    )

    print(stats)

    print("\n")
    print("=" * 60)
    print("KNOWLEDGE UPLOAD COMPLETED")
    print("=" * 60)

    print(
        f"\nUploaded vectors: "
        f"{len(pinecone_records)}"
    )

    print(
        f"Index: "
        f"{PINECONE_INDEX_NAME}"
    )

    print(
        f"Namespace: "
        f"{PINECONE_NAMESPACE}"
    )

    print(
        "\nNext step:"
    )

    print(
        "Run:"
    )

    print(
        "python -m backend.knowledge.knowledge_search"
    )

    return True


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    upload_knowledge()