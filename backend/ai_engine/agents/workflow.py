
# ============================================================
# CropValor - LANGGRAPH MULTI-AGENT WORKFLOW
# ANN + SHAP + DECISION + IMPACT + ARII + PINECONE + QWEN
# ============================================================

import time
from typing import Any, TypedDict

from langgraph.graph import StateGraph, END

# Existing project modules
from backend.ai_engine.preprocessing.preprocessing import preprocess_input
from backend.ai_engine.ann.predict import predict_utilization
from backend.ai_engine.decision_engine.decision import make_decision
from backend.ai_engine.shape_engine.explainer import explain_prediction
from backend.ai_engine.impact_engine.impact import calculate_impact
from backend.ai_engine.impact_engine.quantitative_impact import (
    calculate_quantitative_impact,
)
from backend.ai_engine.recommandation.recommendation import (
    generate_recommendation,
)
from backend.knowledge.knowledge_search import search_agricultural_knowledge


# ============================================================
# SHARED WORKFLOW STATE
# ============================================================

class AgroResidueState(TypedDict, total=False):
    input_data: dict[str, Any]
    cleaned_data: dict[str, Any]

    prediction_result: dict[str, Any]
    shap_result: dict[str, Any]

    decision_result: dict[str, Any]
    utilization: str
    feasibility: str
    feasibility_score: float

    impact_result: dict[str, Any]
    quantitative_impact_result: dict[str, Any]

    knowledge_result: dict[str, Any]
    recommendation_result: dict[str, Any]

    result: dict[str, Any]


# ============================================================
# LOGGING AND EXECUTION TIME
# ============================================================

def log_agent(name: str, message: str) -> None:
    print(f"\n[AGENT: {name}] {message}", flush=True)


def run_timed(name: str, function, *args, **kwargs):
    start_time = time.perf_counter()

    log_agent(name, "STARTED")

    try:
        result = function(*args, **kwargs)

        elapsed = time.perf_counter() - start_time
        log_agent(name, f"COMPLETED in {elapsed:.2f}s")

        return result

    except Exception as error:
        elapsed = time.perf_counter() - start_time

        log_agent(
            name,
            f"FAILED after {elapsed:.2f}s: {error}",
        )

        raise


# ============================================================
# INPUT FIELD NORMALIZATION
# Supports both old and required field names.
# ============================================================

def normalize_input_fields(
    input_data: dict[str, Any],
) -> dict[str, Any]:

    if not isinstance(input_data, dict):
        raise ValueError("Input data must be a dictionary.")

    # Work on a copy; do not modify the original input.
    data = dict(input_data)

    aliases = {
        "storage": "storage_available",
        "transport": "transport_available",
        "equipment": "equipment_available",
    }

    for old_name, required_name in aliases.items():

        if required_name not in data and old_name in data:
            data[required_name] = data[old_name]

    return data


# ============================================================
# AGENT 1 - INPUT PREPROCESSING
# ============================================================

def preprocessing_agent(
    state: AgroResidueState,
) -> dict[str, Any]:

    input_data = state.get("input_data")

    if not isinstance(input_data, dict) or not input_data:
        raise ValueError(
            "input_data must be a non-empty dictionary."
        )

    normalized_data = normalize_input_fields(input_data)

    cleaned_data = run_timed(
        "PREPROCESSING",
        preprocess_input,
        normalized_data,
    )

    if not isinstance(cleaned_data, dict):
        raise ValueError(
            "Preprocessing returned invalid data."
        )

    return {
        "cleaned_data": cleaned_data,
    }


# ============================================================
# AGENT 2 - ANN PREDICTION + SHAP EXPLAINABILITY
# ============================================================

def prediction_agent(
    state: AgroResidueState,
) -> dict[str, Any]:

    cleaned_data = state["cleaned_data"]

    prediction = run_timed(
        "ANN PREDICTION",
        predict_utilization,
        cleaned_data,
    )

    if not isinstance(prediction, dict):
        raise ValueError(
            "ANN returned an invalid prediction."
        )

    predicted_pathway = prediction.get(
        "pathway",
        prediction.get("predicted_pathway"),
    )

    if not predicted_pathway:
        raise ValueError(
            "ANN did not return a utilization pathway."
        )

    # SHAP failure should not stop the complete workflow.
    try:
        shap_result = run_timed(
            "SHAP EXPLAINABILITY",
            explain_prediction,
            cleaned_data,
        )

        if not isinstance(shap_result, dict):
            raise ValueError(
                "SHAP returned an invalid result."
            )

    except Exception as error:

        log_agent(
            "SHAP EXPLAINABILITY",
            f"Using fallback: {error}",
        )

        shap_result = {
            "available": False,
            "predicted_pathway": predicted_pathway,
            "features": [],
            "explanation": (
                "SHAP explanation is currently unavailable."
            ),
        }

    return {
        "prediction_result": prediction,
        "shap_result": shap_result,
    }


# ============================================================
# AGENT 3 - UTILIZATION DECISION
# ============================================================

def decision_agent(
    state: AgroResidueState,
) -> dict[str, Any]:

    decision = run_timed(
        "DECISION ENGINE",
        make_decision,
        state["cleaned_data"],
    )

    if not isinstance(decision, dict):
        raise ValueError(
            "Decision Engine returned invalid data."
        )

    prediction = state["prediction_result"]

    predicted_pathway = prediction.get(
        "pathway",
        prediction.get("predicted_pathway", ""),
    )

    utilization = decision.get(
        "utilization",
        decision.get(
            "recommended_pathway",
            decision.get(
                "utilization_pathway",
                predicted_pathway,
            ),
        ),
    )

    if not utilization:
        utilization = predicted_pathway

    feasibility = decision.get(
        "feasibility",
        decision.get(
            "decision_level",
            "Not Available",
        ),
    )

    score = decision.get(
        "feasibility_score",
        decision.get(
            "score",
            decision.get("feasibility_percentage"),
        ),
    )

    # Convert percentage strings into numbers.
    if isinstance(score, str):
        try:
            score = float(
                score.replace("%", "").strip()
            )
        except ValueError:
            score = None

    # Fallback only when the existing engine gives no numeric score.
    if not isinstance(score, (int, float)):
        score = {
            "Very High": 90,
            "High": 80,
            "Medium": 60,
            "Moderate": 60,
            "Low": 40,
            "Very Low": 20,
        }.get(str(feasibility), 50)

    score = max(
        0.0,
        min(100.0, float(score)),
    )

    return {
        "decision_result": decision,
        "utilization": utilization,
        "feasibility": feasibility,
        "feasibility_score": score,
    }


# ============================================================
# AGENT 4 - ECONOMIC + ENVIRONMENTAL IMPACT
# ============================================================

def impact_agent(
    state: AgroResidueState,
) -> dict[str, Any]:

    cleaned_data = state["cleaned_data"]
    utilization = state["utilization"]

    # Existing economic and environmental impact calculation.
    impact = run_timed(
        "IMPACT ENGINE",
        calculate_impact,
        quantity_kg=cleaned_data["quantity_kg"],
        utilization=utilization,
        moisture=cleaned_data["moisture"],
    )

    if not isinstance(impact, dict):
        raise ValueError(
            "Impact Engine returned invalid data."
        )

    # Existing quantitative impact and ARII calculation.
    try:
        quantitative_impact = run_timed(
            "QUANTITATIVE IMPACT + ARII",
            calculate_quantitative_impact,
            quantity_kg=cleaned_data["quantity_kg"],
            utilization=utilization,
            moisture=cleaned_data["moisture"],
            feasibility_score=state["feasibility_score"],
        )

        if not isinstance(quantitative_impact, dict):
            raise ValueError(
                "Quantitative Impact Engine returned invalid data."
            )

    except Exception as error:

        log_agent(
            "QUANTITATIVE IMPACT + ARII",
            f"Using fallback: {error}",
        )

        quantitative_impact = {
            "available": False,
            "error": str(error),
            "base_impact": impact,
            "quantitative_metrics": {
                "useful_output_kg": 0,
                "utilization_efficiency": 0,
            },
            "arii_breakdown": {
                "economic_value": 0,
                "resource_feasibility": state[
                    "feasibility_score"
                ],
                "utilization_efficiency": 0,
                "environmental_benefit": 0,
            },
            "arii": 0,
            "arii_category": "Not Available",
        }

    return {
        "impact_result": impact,
        "quantitative_impact_result": quantitative_impact,
    }


# ============================================================
# AGENT 5 - PINECONE AGRICULTURAL KNOWLEDGE RETRIEVAL
# ============================================================

def knowledge_agent(
    state: AgroResidueState,
) -> dict[str, Any]:

    try:
        knowledge = run_timed(
            "PINECONE KNOWLEDGE RETRIEVAL",
            search_agricultural_knowledge,
            input_data=state["cleaned_data"],
            decision_data=state["decision_result"],
            top_k=5,
        )

        if not isinstance(knowledge, dict):
            raise ValueError(
                "Knowledge search returned invalid data."
            )

        results = knowledge.get("results", [])

        record_count = (
            len(results)
            if isinstance(results, list)
            else 0
        )

        log_agent(
            "PINECONE KNOWLEDGE RETRIEVAL",
            f"Records retrieved: {record_count}",
        )

    except Exception as error:

        log_agent(
            "PINECONE KNOWLEDGE RETRIEVAL",
            f"Using fallback: {error}",
        )

        knowledge = {
            "query": "",
            "results": [],
            "context": "",
            "success": False,
            "error": str(error),
        }

    return {
        "knowledge_result": knowledge,
    }


# ============================================================
# AGENT 6 - FARMER RECOMMENDATION USING QWEN / OLLAMA
# ============================================================

def recommendation_agent(
    state: AgroResidueState,
) -> dict[str, Any]:

    recommendation = run_timed(
        "QWEN RECOMMENDATION",
        generate_recommendation,
        state["cleaned_data"],
        state["decision_result"],
        state["impact_result"],
        state["knowledge_result"],
    )

    if not isinstance(recommendation, dict):
        recommendation = {
            "recommendation": (
                "Recommendation is currently unavailable."
            ),
            "process": [],
            "precautions": [],
            "source": "Fallback",
        }

    # Avoid modifying a dictionary returned by another module.
    recommendation = dict(recommendation)

    # Decision Engine remains the source of the final pathway.
    recommendation["pathway"] = state["utilization"]

    return {
        "recommendation_result": recommendation,
    }


# ============================================================
# AGENT 7 - FINAL RESULT BUILDER
# ============================================================

def final_result_agent(
    state: AgroResidueState,
) -> dict[str, Any]:

    prediction = state["prediction_result"]
    decision = state["decision_result"]
    impact = state["impact_result"]
    quantitative = state["quantitative_impact_result"]

    confidence = prediction.get(
        "confidence",
        0.0,
    )

    confidence_percentage = prediction.get(
        "confidence_percentage",
    )

    if confidence_percentage is None:
        if isinstance(confidence, (int, float)):
            confidence_percentage = confidence * 100
        else:
            confidence_percentage = 0.0

    result = {
        "input": state["cleaned_data"],

        "prediction": {
            "pathway": prediction.get(
                "pathway",
                prediction.get("predicted_pathway"),
            ),
            "confidence": confidence,
            "confidence_percentage": confidence_percentage,
            "probabilities": prediction.get(
                "probabilities",
                {},
            ),
            "top_predictions": prediction.get(
                "top_3",
                prediction.get(
                    "top_predictions",
                    [],
                ),
            ),
        },

        "shap": state["shap_result"],

        "decision": {
            "utilization": state["utilization"],
            "feasibility": state["feasibility"],
            "feasibility_score": state["feasibility_score"],
            **decision,
        },

        "recommendation": state["recommendation_result"],

        "impact": {
            **impact,
            "estimated_value": impact.get(
                "estimated_value",
                0,
            ),
            "co2_reduction": impact.get(
                "co2_reduction",
                0,
            ),
        },

        "quantitative_impact": quantitative,

        "knowledge": state["knowledge_result"],
    }

    log_agent(
        "COORDINATOR",
        "All workflow nodes completed successfully.",
    )

    return {
        "result": result,
    }


# ============================================================
# LANGGRAPH WORKFLOW
# ============================================================

def build_workflow():

    graph = StateGraph(AgroResidueState)

    # Register all workflow agents.
    graph.add_node(
        "preprocessing_agent",
        preprocessing_agent,
    )

    graph.add_node(
        "prediction_agent",
        prediction_agent,
    )

    graph.add_node(
        "decision_agent",
        decision_agent,
    )

    graph.add_node(
        "impact_agent",
        impact_agent,
    )

    graph.add_node(
        "knowledge_agent",
        knowledge_agent,
    )

    graph.add_node(
        "recommendation_agent",
        recommendation_agent,
    )

    graph.add_node(
        "final_result_agent",
        final_result_agent,
    )

    # Set the starting agent.
    graph.set_entry_point("preprocessing_agent")

    # Define the execution sequence.
    graph.add_edge(
        "preprocessing_agent",
        "prediction_agent",
    )

    graph.add_edge(
        "prediction_agent",
        "decision_agent",
    )

    graph.add_edge(
        "decision_agent",
        "impact_agent",
    )

    graph.add_edge(
        "impact_agent",
        "knowledge_agent",
    )

    graph.add_edge(
        "knowledge_agent",
        "recommendation_agent",
    )

    graph.add_edge(
        "recommendation_agent",
        "final_result_agent",
    )

    graph.add_edge(
        "final_result_agent",
        END,
    )

    return graph.compile()


# Compile the graph once when the module is imported.
agroresidue_workflow = build_workflow()


# ============================================================
# PUBLIC FUNCTION - CALL THIS FROM THE BACKEND
# ============================================================

def run_multi_agent_workflow(
    input_data: dict[str, Any],
) -> dict[str, Any]:

    if not isinstance(input_data, dict) or not input_data:
        raise ValueError(
            "input_data must be a non-empty dictionary."
        )

    print("\n" + "=" * 60, flush=True)
    print(
        "CropValor MULTI-AGENT WORKFLOW STARTED",
        flush=True,
    )
    print("=" * 60, flush=True)

    final_state = agroresidue_workflow.invoke(
        {
            "input_data": input_data,
        }
    )

    result = final_state.get("result")

    if not isinstance(result, dict):
        raise RuntimeError(
            "Workflow finished without producing a valid result."
        )

    print(
        "CropValor MULTI-AGENT WORKFLOW FINISHED",
        flush=True,
    )

    return result
