"""Admin business logic for CropValor using normalized tables."""

from datetime import datetime
from zoneinfo import ZoneInfo

from backend.auth import (
    connect_db as connect_auth_db,
    ADMIN_USER_ID,
)
from backend.database.database import get_connection


def _analysis_select_sql(where_clause=""):
    """Return a flat analysis record assembled from normalized tables."""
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


def get_admin_stats() -> dict:
    """Return admin dashboard statistics."""

    with connect_auth_db() as auth_conn:
        total_users = auth_conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        admin_count = auth_conn.execute(
            "SELECT COUNT(*) FROM users WHERE id = ?",
            (ADMIN_USER_ID,),
        ).fetchone()[0]

        regular_users = total_users - admin_count

    with get_connection() as conn:
        total_analyses = conn.execute(
            "SELECT COUNT(*) FROM analyses"
        ).fetchone()[0]

        today = datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).date().isoformat()

        today_analyses = conn.execute(
            """
            SELECT COUNT(*)
            FROM analyses
            WHERE substr(created_at, 1, 10) = ?
            """,
            (today,),
        ).fetchone()[0]

        crop_rows = conn.execute(
            """
            SELECT
                COALESCE(NULLIF(TRIM(ai.crop), ''), 'Unknown') AS crop,
                COUNT(*) AS count
            FROM analyses AS a
            LEFT JOIN analysis_inputs AS ai
                ON ai.analysis_id = a.id
            GROUP BY COALESCE(NULLIF(TRIM(ai.crop), ''), 'Unknown')
            ORDER BY count DESC
            """
        ).fetchall()

        pathway_rows = conn.execute(
            """
            SELECT
                COALESCE(
                    NULLIF(TRIM(ia.utilization), ''),
                    NULLIF(TRIM(p.prediction), ''),
                    'Not Available'
                ) AS pathway,
                COUNT(*) AS count
            FROM analyses AS a
            LEFT JOIN impact_analysis AS ia
                ON ia.analysis_id = a.id
            LEFT JOIN predictions AS p
                ON p.analysis_id = a.id
            GROUP BY pathway
            ORDER BY count DESC
            """
        ).fetchall()

    return {
        "success": True,
        "stats": {
            "total_users": total_users,
            "regular_users": regular_users,
            "admin_count": admin_count,
            "total_analyses": total_analyses,
            "today_analyses": today_analyses,
        },
        "crop_statistics": [dict(row) for row in crop_rows],
        "pathway_statistics": [dict(row) for row in pathway_rows],
    }


def get_all_users() -> dict:
    """Return registered users with their analysis counts."""

    with connect_auth_db() as auth_conn:
        users = auth_conn.execute(
            """
            SELECT id, name, email, created_at
            FROM users
            ORDER BY id DESC
            """
        ).fetchall()

    with get_connection() as conn:
        analysis_counts = conn.execute(
            """
            SELECT user_id, COUNT(*) AS analysis_count
            FROM analyses
            GROUP BY user_id
            """
        ).fetchall()

    count_by_user = {
        row["user_id"]: row["analysis_count"]
        for row in analysis_counts
    }

    user_list = []

    for user in users:
        item = dict(user)
        item["role"] = (
            "admin"
            if int(item["id"]) == int(ADMIN_USER_ID)
            else "user"
        )
        item["analysis_count"] = count_by_user.get(item["id"], 0)
        user_list.append(item)

    return {
        "success": True,
        "count": len(user_list),
        "data": user_list,
    }


def delete_user(user_id: int) -> dict:
    """Delete a regular user and their analysis history."""

    if int(user_id) == int(ADMIN_USER_ID):
        return {
            "success": False,
            "status_code": 400,
            "message": "The configured admin account cannot be deleted.",
        }

    with connect_auth_db() as auth_conn:
        target_user = auth_conn.execute(
            """
            SELECT id, name, email
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()

    if target_user is None:
        return {
            "success": False,
            "status_code": 404,
            "message": "User not found.",
        }

    # Both auth and analysis use the same SQLite file. Delete analyses
    # first; their child rows are removed through ON DELETE CASCADE.
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM analyses WHERE user_id = ?",
            (user_id,),
        )
        conn.commit()

    with connect_auth_db() as auth_conn:
        cursor = auth_conn.execute(
            "DELETE FROM users WHERE id = ?",
            (user_id,),
        )
        auth_conn.commit()

        if cursor.rowcount == 0:
            return {
                "success": False,
                "status_code": 404,
                "message": "User no longer exists.",
            }

    return {
        "success": True,
        "message": "User and their analysis history deleted successfully.",
        "deleted_user_id": user_id,
    }


def get_all_admin_analyses() -> dict:
    """Return all analyses with their normalized detail records."""

    with get_connection() as conn:
        rows = conn.execute(
            _analysis_select_sql(
                "ORDER BY a.created_at DESC, a.id DESC"
            )
        ).fetchall()

    records = [dict(row) for row in rows]

    return {
        "success": True,
        "count": len(records),
        "data": records,
    }


def get_user_analyses(user_id: int):
    """Return a user's profile and their analysis history."""

    with connect_auth_db() as auth_conn:
        user = auth_conn.execute(
            """
            SELECT id, name, email, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()

    if user is None:
        return None

    user_data = dict(user)
    user_data["role"] = (
        "admin"
        if int(user_data["id"]) == int(ADMIN_USER_ID)
        else "user"
    )

    with get_connection() as conn:
        rows = conn.execute(
            _analysis_select_sql(
                """
                WHERE a.user_id = ?
                ORDER BY a.created_at DESC, a.id DESC
                """
            ),
            (user_id,),
        ).fetchall()

    return {
        "success": True,
        "user": user_data,
        "count": len(rows),
        "data": [dict(row) for row in rows],
    }
