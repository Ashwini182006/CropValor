# ============================================================
# CropValor
# NORMALIZED DATABASE MODULE
#
# SQLite database:
#   - users
#   - analyses (master table only)
#   - analysis_inputs
#   - predictions
#   - recommendations
#   - impact_analysis
#   - knowledge_retrieval
#   - analysis_metrics
#
# Existing analysis data is migrated from old duplicate columns
# into the related tables before the old analyses table is rebuilt.
# ============================================================

import json
import sqlite3
from datetime import datetime
from pathlib import Path


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "agro_residue.db"


# Columns are stored in their respective normalized tables.
INPUT_FIELDS = {
    "crop",
    "residue_type",
    "quantity_kg",
    "moisture",
    "location",
    "disposal_method",
    "storage_available",
    "transport_available",
    "equipment_available",
    "budget_inr",
    "distance_km",
}

PREDICTION_FIELDS = {
    "prediction",
    "decision_level",
    "confidence",
    "reasoning",
}

RECOMMENDATION_FIELDS = {
    "recommendation",
    "recommendation_data",
    "alternative_pathways",
}

IMPACT_FIELDS = {
    "estimated_value",
    "estimated_cost",
    "net_profit",
    "rate_per_kg",
    "co2_reduction",
    "trees_equivalent",
    "utilization",
}

KNOWLEDGE_FIELDS = {
    "knowledge_query",
    "knowledge_context",
    "knowledge_sources",
}

METRIC_FIELDS = {
    "feasibility",
    "scores",
    "full_result",
}

RELATED_FIELDS = (
    INPUT_FIELDS
    | PREDICTION_FIELDS
    | RECOMMENDATION_FIELDS
    | IMPACT_FIELDS
    | KNOWLEDGE_FIELDS
    | METRIC_FIELDS
)

MASTER_FIELDS = {"user_id", "created_at"}

TABLE_FIELD_MAP = {
    "analysis_inputs": INPUT_FIELDS,
    "predictions": PREDICTION_FIELDS,
    "recommendations": RECOMMENDATION_FIELDS,
    "impact_analysis": IMPACT_FIELDS,
    "knowledge_retrieval": KNOWLEDGE_FIELDS,
    "analysis_metrics": METRIC_FIELDS,
}


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():
    """Return a SQLite connection with row access by column name."""

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(DATABASE_PATH), timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ============================================================
# HELPERS
# ============================================================

def serialize(value):
    """Serialize dictionaries and lists before storing them in SQLite."""

    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)

    if isinstance(value, (str, int, float, type(None))):
        return value

    return str(value)


def deserialize(value):
    """Decode JSON strings when possible."""

    if not isinstance(value, str):
        return value

    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return value


def _table_columns(cursor, table_name):
    """Return the column names for a table."""

    cursor.execute(f'PRAGMA table_info("{table_name}")')
    return {row["name"] for row in cursor.fetchall()}


def _table_exists(cursor, table_name):
    cursor.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,),
    )
    return cursor.fetchone() is not None


def _create_related_tables(cursor):
    """Create all normalized analysis detail tables."""

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analysis_inputs (
            analysis_id INTEGER PRIMARY KEY,
            crop TEXT,
            residue_type TEXT,
            quantity_kg REAL,
            moisture REAL,
            location TEXT,
            disposal_method TEXT,
            storage_available TEXT,
            transport_available TEXT,
            equipment_available TEXT,
            budget_inr REAL,
            distance_km REAL,
            FOREIGN KEY (analysis_id)
                REFERENCES analyses(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            analysis_id INTEGER PRIMARY KEY,
            prediction TEXT,
            decision_level TEXT,
            confidence REAL,
            reasoning TEXT,
            FOREIGN KEY (analysis_id)
                REFERENCES analyses(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recommendations (
            analysis_id INTEGER PRIMARY KEY,
            recommendation TEXT,
            recommendation_data TEXT,
            alternative_pathways TEXT,
            FOREIGN KEY (analysis_id)
                REFERENCES analyses(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS impact_analysis (
            analysis_id INTEGER PRIMARY KEY,
            estimated_value REAL,
            estimated_cost REAL,
            net_profit REAL,
            rate_per_kg REAL,
            co2_reduction REAL,
            trees_equivalent REAL,
            utilization REAL,
            FOREIGN KEY (analysis_id)
                REFERENCES analyses(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS knowledge_retrieval (
            analysis_id INTEGER PRIMARY KEY,
            knowledge_query TEXT,
            knowledge_context TEXT,
            knowledge_sources TEXT,
            FOREIGN KEY (analysis_id)
                REFERENCES analyses(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analysis_metrics (
            analysis_id INTEGER PRIMARY KEY,
            feasibility REAL,
            scores TEXT,
            full_result TEXT,
            FOREIGN KEY (analysis_id)
                REFERENCES analyses(id) ON DELETE CASCADE
        )
    """)


def _migrate_legacy_analysis_columns(cursor):
    """
    Copy values from legacy duplicate columns in analyses into their
    normalized child tables. Existing non-NULL child values are retained.
    """

    legacy_columns = _table_columns(cursor, "analyses")

    for table_name, fields in TABLE_FIELD_MAP.items():
        available_fields = sorted(fields & legacy_columns)
        if not available_fields:
            continue

        child_columns = _table_columns(cursor, table_name)
        available_fields = [
            field for field in available_fields if field in child_columns
        ]
        if not available_fields:
            continue

        insert_columns = ["analysis_id"] + available_fields
        select_columns = ["id"] + available_fields

        placeholders = ", ".join("?" for _ in insert_columns)
        column_sql = ", ".join(insert_columns)
        select_sql = ", ".join(select_columns)

        updates = ", ".join(
            f"{field} = COALESCE({table_name}.{field}, excluded.{field})"
            for field in available_fields
        )

        sql = f"""
            INSERT INTO {table_name} ({column_sql})
            SELECT {select_sql}
            FROM analyses
            ON CONFLICT(analysis_id) DO UPDATE SET {updates}
        """

        # SQLite versions before 3. insert-select UPSERT parsing can
        # interpret ON as a join clause; WHERE 1 makes the SELECT explicit.
        sql = f"""
            INSERT INTO {table_name} ({column_sql})
            SELECT {select_sql}
            FROM analyses
            WHERE 1
            ON CONFLICT(analysis_id) DO UPDATE SET {updates}
        """
        cursor.execute(sql)


def _rebuild_analyses_as_master(cursor):
    """
    Rebuild analyses with only id, user_id and created_at.
    This is required because SQLite cannot safely remove an arbitrary
    set of columns from an existing table on all supported versions.
    """

    current_columns = _table_columns(cursor, "analyses")
    required_columns = {"id", "user_id", "created_at"}

    # Already normalized; no rebuild required.
    if current_columns == required_columns:
        return

    if "id" not in current_columns:
        raise RuntimeError(
            "Cannot migrate analyses table: required 'id' column is missing."
        )

    cursor.execute("DROP TABLE IF EXISTS analyses_master_new")
    cursor.execute("""
        CREATE TABLE analyses_master_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    user_id_expression = "user_id" if "user_id" in current_columns else "NULL"
    created_at_expression = (
        "created_at" if "created_at" in current_columns else "NULL"
    )

    # Preserve valid user references. Invalid/orphaned IDs are set to NULL
    # so the new foreign-key constraint does not block the migration.
    cursor.execute(f"""
        INSERT INTO analyses_master_new (id, user_id, created_at)
        SELECT
            id,
            CASE
                WHEN {user_id_expression} IS NOT NULL
                     AND EXISTS (
                         SELECT 1 FROM users
                         WHERE users.id = analyses.{user_id_expression}
                     )
                THEN {user_id_expression}
                ELSE NULL
            END,
            {created_at_expression}
        FROM analyses
    """)

    cursor.execute("DROP TABLE analyses")
    cursor.execute(
        "ALTER TABLE analyses_master_new RENAME TO analyses"
    )


def _create_indexes(cursor):
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_analyses_user_id
        ON analyses(user_id)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_analyses_created_at
        ON analyses(created_at)
    """)


# ============================================================
# INITIALIZE DATABASE AND MIGRATE OLD SCHEMA
# ============================================================

def init_db():
    """
    Create users and normalized analysis tables.
    Migrate legacy duplicate columns before rebuilding analyses.
    """

    conn = get_connection()

    try:
        # SQLite requires foreign-key enforcement to be disabled before
        # the migration transaction when rebuilding a referenced parent
        # table. Child rows are preserved; constraints are checked again
        # after the migration commits.
        conn.execute("PRAGMA foreign_keys = OFF")
        cursor = conn.cursor()

        # User accounts remain in this same SQLite database.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                profile_photo BLOB,
                profile_photo_type TEXT
            )
        """)

        # Create analyses if this is a new database.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                created_at TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        # Child tables must exist before old data is copied into them.
        _create_related_tables(cursor)

        # Transfer old duplicate-column data before removing those columns.
        _migrate_legacy_analysis_columns(cursor)

        # Rebuild master table without duplicate detail columns.
        _rebuild_analyses_as_master(cursor)

        _create_indexes(cursor)
        conn.commit()

        # Re-enable constraints and verify the migrated database.
        conn.execute("PRAGMA foreign_keys = ON")
        violations = conn.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(
                f"Database foreign-key check failed: {len(violations)} violation(s)."
            )

    except Exception:
        conn.rollback()
        conn.execute("PRAGMA foreign_keys = ON")
        raise

    finally:
        conn.close()


# ============================================================
# INTERNAL DATA HELPERS
# ============================================================

def _upsert_related_record(cursor, table_name, data):
    """Insert or update one analysis detail table."""

    fields = sorted(TABLE_FIELD_MAP[table_name])
    supplied_fields = [field for field in fields if field in data]

    if not supplied_fields:
        return

    columns = ["analysis_id"] + supplied_fields
    values = [data["analysis_id"]] + [
        serialize(data[field]) for field in supplied_fields
    ]

    placeholders = ", ".join("?" for _ in columns)
    column_sql = ", ".join(columns)

    updates = ", ".join(
        f"{field} = excluded.{field}" for field in supplied_fields
    )

    cursor.execute(
        f"""
        INSERT INTO {table_name} ({column_sql})
        VALUES ({placeholders})
        ON CONFLICT(analysis_id) DO UPDATE SET {updates}
        """,
        values,
    )


def _analysis_select_sql(where_clause):
    """Build a joined query returning the old flat dictionary format."""

    return f"""
        SELECT
            a.id,
            a.user_id,
            a.created_at,
            ai.crop,
            ai.residue_type,
            ai.quantity_kg,
            ai.moisture,
            ai.location,
            ai.disposal_method,
            ai.storage_available,
            ai.transport_available,
            ai.equipment_available,
            ai.budget_inr,
            ai.distance_km,
            p.prediction,
            p.decision_level,
            p.confidence,
            p.reasoning,
            r.recommendation,
            r.recommendation_data,
            r.alternative_pathways,
            ia.estimated_value,
            ia.estimated_cost,
            ia.net_profit,
            ia.rate_per_kg,
            ia.co2_reduction,
            ia.trees_equivalent,
            ia.utilization,
            kr.knowledge_query,
            kr.knowledge_context,
            kr.knowledge_sources,
            am.feasibility,
            am.scores,
            am.full_result
        FROM analyses AS a
        LEFT JOIN analysis_inputs AS ai
            ON ai.analysis_id = a.id
        LEFT JOIN predictions AS p
            ON p.analysis_id = a.id
        LEFT JOIN recommendations AS r
            ON r.analysis_id = a.id
        LEFT JOIN impact_analysis AS ia
            ON ia.analysis_id = a.id
        LEFT JOIN knowledge_retrieval AS kr
            ON kr.analysis_id = a.id
        LEFT JOIN analysis_metrics AS am
            ON am.analysis_id = a.id
        {where_clause}
    """


def _deserialize_analysis(row):
    """Return a normal dictionary and decode JSON-backed fields."""

    if row is None:
        return None

    result = dict(row)
    for field in (
        "recommendation_data",
        "alternative_pathways",
        "knowledge_sources",
        "scores",
        "full_result",
    ):
        if field in result:
            result[field] = deserialize(result[field])

    return result


# ============================================================
# CREATE ANALYSIS
# ============================================================

def create_analysis(data, user_id):
    """Save one master record and its related normalized records."""

    if user_id is None:
        raise ValueError("Authenticated user ID is required.")

    if not isinstance(data, dict):
        raise ValueError("Analysis data must be a dictionary.")

    data = {key: serialize(value) for key, value in data.items()}

    created_at = data.get(
        "created_at",
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # Ensure that the supplied user exists.
        user = cursor.execute(
            "SELECT id FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()

        if user is None:
            raise ValueError("The supplied user_id does not exist.")

        cursor.execute(
            """
            INSERT INTO analyses (user_id, created_at)
            VALUES (?, ?)
            """,
            (user_id, created_at),
        )

        analysis_id = cursor.lastrowid

        related_data = dict(data)
        related_data["analysis_id"] = analysis_id

        for table_name in TABLE_FIELD_MAP:
            _upsert_related_record(cursor, table_name, related_data)

        conn.commit()
        return analysis_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# GET ALL ANALYSES FOR ONE USER
# ============================================================

def get_all_analyses(user_id):
    """Return all analyses owned by one user, with related details."""

    conn = get_connection()

    try:
        rows = conn.execute(
            _analysis_select_sql(
                "WHERE a.user_id = ? ORDER BY a.id DESC"
            ),
            (user_id,),
        ).fetchall()

        return [_deserialize_analysis(row) for row in rows]

    finally:
        conn.close()


# ============================================================
# GET SINGLE ANALYSIS — OWNER ONLY
# ============================================================

def get_analysis(analysis_id, user_id):
    """Return one analysis only when it belongs to the specified user."""

    conn = get_connection()

    try:
        row = conn.execute(
            _analysis_select_sql(
                "WHERE a.id = ? AND a.user_id = ?"
            ),
            (analysis_id, user_id),
        ).fetchone()

        return _deserialize_analysis(row)

    finally:
        conn.close()


# ============================================================
# UPDATE ANALYSIS — OWNER ONLY
# ============================================================

def update_analysis(analysis_id, data, user_id):
    """Update fields in their correct normalized tables."""

    if not isinstance(data, dict):
        raise ValueError("Analysis data must be a dictionary.")

    conn = get_connection()

    try:
        cursor = conn.cursor()

        owner = cursor.execute(
            """
            SELECT id
            FROM analyses
            WHERE id = ? AND user_id = ?
            """,
            (analysis_id, user_id),
        ).fetchone()

        if owner is None:
            return False

        # created_at belongs to the master table.
        if "created_at" in data:
            cursor.execute(
                """
                UPDATE analyses
                SET created_at = ?
                WHERE id = ? AND user_id = ?
                """,
                (serialize(data["created_at"]), analysis_id, user_id),
            )

        related_data = {
            key: serialize(value) for key, value in data.items()
        }
        related_data["analysis_id"] = analysis_id

        for table_name, fields in TABLE_FIELD_MAP.items():
            if fields.intersection(data.keys()):
                _upsert_related_record(
                    cursor, table_name, related_data
                )

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# DELETE ANALYSIS — OWNER ONLY
# ============================================================

def delete_analysis(analysis_id, user_id):
    """Delete one owned analysis and its related rows by cascade."""

    conn = get_connection()

    try:
        cursor = conn.execute(
            """
            DELETE FROM analyses
            WHERE id = ? AND user_id = ?
            """,
            (analysis_id, user_id),
        )

        conn.commit()
        return cursor.rowcount > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# KNOWLEDGE RETRIEVAL HELPERS
# ============================================================

def save_knowledge_data(
    analysis_id,
    knowledge_query=None,
    knowledge_context=None,
    knowledge_sources=None,
):
    """Save knowledge retrieval data only in its normalized table."""

    conn = get_connection()

    try:
        exists = conn.execute(
            "SELECT id FROM analyses WHERE id = ?",
            (analysis_id,),
        ).fetchone()

        if exists is None:
            return False

        cursor = conn.cursor()
        _upsert_related_record(
            cursor,
            "knowledge_retrieval",
            {
                "analysis_id": analysis_id,
                "knowledge_query": serialize(knowledge_query),
                "knowledge_context": serialize(knowledge_context),
                "knowledge_sources": serialize(knowledge_sources),
            },
        )

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_knowledge_data(analysis_id):
    """Return knowledge retrieval details for one analysis."""

    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT
                kr.knowledge_query,
                kr.knowledge_context,
                kr.knowledge_sources
            FROM analyses AS a
            LEFT JOIN knowledge_retrieval AS kr
                ON kr.analysis_id = a.id
            WHERE a.id = ?
            """,
            (analysis_id,),
        ).fetchone()

        if row is None:
            return None

        result = dict(row)
        result["knowledge_sources"] = deserialize(
            result.get("knowledge_sources")
        )
        return result

    finally:
        conn.close()


def has_knowledge_data(analysis_id):
    """Check whether an analysis has saved knowledge context."""

    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT kr.knowledge_context
            FROM analyses AS a
            LEFT JOIN knowledge_retrieval AS kr
                ON kr.analysis_id = a.id
            WHERE a.id = ?
            """,
            (analysis_id,),
        ).fetchone()

        return bool(row and row["knowledge_context"])

    finally:
        conn.close()


# ============================================================
# INITIALIZE DATABASE
# ============================================================

init_db()
