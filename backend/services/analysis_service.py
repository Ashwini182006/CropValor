
"""Business logic for CropValor analysis."""

import json
import traceback
from datetime import datetime

from backend.ai_engine.agents.workflow import run_multi_agent_workflow
from backend.database.database import create_analysis


def json_text(value):
    """Convert dictionaries and lists to JSON text for SQLite storage."""
    if value is None:
        return None

    if isinstance(value, (dict, list)):
        return json.dumps(
            value,
            ensure_ascii=False,
            default=str,
        )

    return str(value)


def first_value(*values, default=None):
    """Return the first value that is not None or an empty string."""
    for value in values:
        if value is not None and value != "":
            return value
    return default


def run_analysis(input_data: dict, user_id: int) -> dict:
    """
    Run the existing AI workflow, save its result for the authenticated
    user, and return the existing API response structure.
    """
    try:
        print("\n==========================================", flush=True)
        print("[ANALYSIS SERVICE]", flush=True)
        print(f"Authenticated user ID: {user_id}", flush=True)
        print("Input Data:", input_data, flush=True)
        print("\nRunning Multi-Agent AI Workflow...", flush=True)

        # Do not change or bypass the existing AI Engine.
        result = run_multi_agent_workflow(input_data)

        if not isinstance(result, dict):
            raise ValueError(
                "AI engine returned an invalid result. Expected dictionary."
            )

        print("Multi-Agent Workflow returned a result.", flush=True)

        # Exact top-level keys returned by workflow.py.
        result_input = result.get("input", input_data)
        prediction = result.get("prediction", {})
        recommendation = result.get("recommendation", {})
        decision = result.get("decision", {})
        impact = result.get("impact", {})
        quantitative = result.get("quantitative_impact", {})
        knowledge = result.get("knowledge", {})

        # Protect the database mapping against unexpected result types.
        if not isinstance(result_input, dict):
            result_input = input_data

        if not isinstance(prediction, dict):
            prediction = {}

        if not isinstance(recommendation, dict):
            recommendation = {}

        if not isinstance(decision, dict):
            decision = {}

        if not isinstance(impact, dict):
            impact = {}

        if not isinstance(quantitative, dict):
            quantitative = {}

        if not isinstance(knowledge, dict):
            knowledge = {}

        # Final utilization pathway comes from the workflow's decision.
        utilization = first_value(
            decision.get("utilization"),
            decision.get("recommended_pathway"),
            decision.get("utilization_pathway"),
            prediction.get("pathway"),
            prediction.get("predicted_pathway"),
            default="Not Available",
        )

        prediction_pathway = first_value(
            prediction.get("pathway"),
            prediction.get("predicted_pathway"),
            default="Not Available",
        )

        recommendation_summary = first_value(
            recommendation.get("summary"),
            recommendation.get("recommendation"),
            recommendation.get("message"),
            default="Not Available",
        )

        confidence = first_value(
            prediction.get("confidence_percentage"),
            prediction.get("confidence"),
            decision.get("confidence_percentage"),
            decision.get("confidence"),
        )

        # Preserve the existing database column names.
        analysis_data = {
            # Farmer input
            "crop": result_input.get(
                "crop", input_data.get("crop")
            ),
            "residue_type": result_input.get(
                "residue_type", input_data.get("residue_type")
            ),
            "quantity_kg": result_input.get(
                "quantity_kg", input_data.get("quantity_kg")
            ),
            "moisture": result_input.get(
                "moisture", input_data.get("moisture")
            ),
            "location": result_input.get(
                "location", input_data.get("location")
            ),
            "disposal_method": result_input.get(
                "disposal_method", input_data.get("disposal_method")
            ),
            "storage_available": result_input.get(
                "storage_available",
                input_data.get("storage_available", input_data.get("storage")),
            ),
            "transport_available": result_input.get(
                "transport_available",
                input_data.get("transport_available", input_data.get("transport")),
            ),
            "equipment_available": result_input.get(
                "equipment_available",
                input_data.get("equipment_available", input_data.get("equipment")),
            ),
            "budget_inr": result_input.get(
                "budget_inr", input_data.get("budget_inr")
            ),
            "distance_km": result_input.get(
                "distance_km", input_data.get("distance_km")
            ),

            # Prediction and recommendation
            "prediction": prediction_pathway,
            "recommendation": recommendation_summary,
            "recommendation_data": json_text(recommendation),

            # Decision engine
            "decision_level": first_value(
                decision.get("decision_level"),
                decision.get("feasibility"),
            ),
            "feasibility": decision.get("feasibility"),
            "confidence": confidence,
            "reasoning": json_text(decision.get("reasoning")),
            "scores": json_text(decision.get("scores")),
            "alternative_pathways": json_text(
                first_value(
                    decision.get("alternative_pathways"),
                    decision.get("alternatives"),
                )
            ),

            # Economic and environmental impact
            "estimated_value": impact.get("estimated_value", 0),
            "estimated_cost": impact.get("estimated_cost", 0),
            "net_profit": impact.get("net_profit", 0),
            "rate_per_kg": impact.get("rate_per_kg", 0),
            "co2_reduction": impact.get("co2_reduction", 0),
            "trees_equivalent": impact.get("trees_equivalent", 0),

            # Final pathway. Check the database column type below.
            "utilization": utilization,

            # Complete workflow result
            "full_result": json_text(result),

            # Pinecone knowledge fields
            "knowledge_query": knowledge.get("query"),
            "knowledge_context": knowledge.get("context"),
            "knowledge_sources": json_text(
                knowledge.get("results", [])
            ),

            # Analysis creation timestamp
            "created_at": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
        }

        print("\n========== DATABASE RECORD ==========", flush=True)
        for key, value in analysis_data.items():
            print(f"{key}: {value}", flush=True)
        print("======================================", flush=True)

        # Save under the authenticated user's ID.
        analysis_id = create_analysis(
            analysis_data,
            user_id,
        )

        print(
            f"[SUCCESS] Analysis saved: ID {analysis_id}, "
            f"User ID {user_id}",
            flush=True,
        )

        # Keep the existing frontend/API response structure.
        return {
            "success": True,
            "analysis_id": analysis_id,
            "result": result,
        }

    except Exception:
        print("\n[ERROR in analysis_service.run_analysis]", flush=True)
        traceback.print_exc()
        raise
