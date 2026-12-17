
# ============================================================
# CropValor - MAIN AI ENGINE
# ANN + SHAP + DECISION + IMPACT + ARII + PINECONE + QWEN
# WITH EXECUTION TIMING AND TERMINAL LOGGING
# ============================================================

import time
import traceback

from backend.ai_engine.preprocessing.preprocessing import preprocess_input
from backend.ai_engine.ann.predict import predict_utilization
from backend.ai_engine.decision_engine.decision import make_decision
from backend.ai_engine.recommandation.recommendation import generate_recommendation
from backend.ai_engine.impact_engine.impact import calculate_impact
from backend.ai_engine.impact_engine.quantitative_impact import (
    calculate_quantitative_impact
)
from backend.ai_engine.shape_engine.explainer import explain_prediction
from backend.knowledge.knowledge_search import (
    search_agricultural_knowledge
)


# ============================================================
# TIMING HELPER
# ============================================================

def timed_step(step_name, function, *args, **kwargs):
    """Execute a pipeline step and log its execution time."""

    start_time = time.perf_counter()

    print(
        f"\n[START] {step_name}",
        flush=True
    )

    try:
        output = function(*args, **kwargs)

        elapsed = time.perf_counter() - start_time

        print(
            f"[DONE] {step_name} | {elapsed:.2f} seconds",
            flush=True
        )

        return output

    except Exception as error:
        elapsed = time.perf_counter() - start_time

        print(
            f"[ERROR] {step_name} | "
            f"{elapsed:.2f} seconds | {error}",
            flush=True
        )

        raise


# ============================================================
# MAIN ANALYSIS FUNCTION
# ============================================================

def analyze_residue(data):
    """
    Complete CropValor analysis pipeline.

    Preprocessing
        -> ANN Prediction
        -> SHAP Explainability
        -> Decision Engine
        -> Impact Engine
        -> Quantitative Impact + ARII
        -> Pinecone Knowledge Retrieval
        -> Qwen Recommendation
        -> Final Result

    Execution time for every major step is printed in terminal.
    """

    pipeline_start = time.perf_counter()

    print("\n" + "=" * 65, flush=True)
    print("CropValor - ANALYSIS STARTED", flush=True)
    print("=" * 65, flush=True)

    # --------------------------------------------------------
    # 1. PREPROCESSING
    # --------------------------------------------------------

    cleaned_data = timed_step(
        "1. INPUT PREPROCESSING",
        preprocess_input,
        data
    )

    print("\n========== PREPROCESSED INPUT ==========", flush=True)
    print(cleaned_data, flush=True)

    # --------------------------------------------------------
    # 2. ANN PREDICTION
    # --------------------------------------------------------

    prediction_result = timed_step(
        "2. ANN PREDICTION",
        predict_utilization,
        cleaned_data
    )

    if not isinstance(prediction_result, dict):
        raise ValueError(
            "ANN prediction must return a dictionary."
        )

    print("\n========== ANN PREDICTION RESULT ==========", flush=True)
    print(prediction_result, flush=True)

    prediction = prediction_result.get(
        "pathway",
        prediction_result.get("predicted_pathway")
    )

    confidence = prediction_result.get("confidence", 0.0)

    confidence_percentage = prediction_result.get(
        "confidence_percentage",
        confidence * 100
        if isinstance(confidence, (int, float))
        else 0.0
    )

    probabilities = prediction_result.get("probabilities", {})

    top_predictions = prediction_result.get(
        "top_3",
        prediction_result.get("top_predictions", [])
    )

    if prediction is None:
        raise ValueError(
            "ANN prediction did not return a valid pathway."
        )

    # --------------------------------------------------------
    # 3. SHAP EXPLAINABLE AI
    # Failure here does not stop the complete analysis.
    # --------------------------------------------------------

    try:
        shap_result = timed_step(
            "3. SHAP EXPLAINABILITY",
            explain_prediction,
            cleaned_data
        )

        if not isinstance(shap_result, dict):
            shap_result = {
                "available": False,
                "predicted_pathway": prediction,
                "features": [],
                "explanation": "SHAP returned an invalid result."
            }

    except Exception as error:
        print(
            f"[WARNING] SHAP unavailable: {error}",
            flush=True
        )

        shap_result = {
            "available": False,
            "predicted_pathway": prediction,
            "features": [],
            "explanation": (
                "SHAP explanation could not be generated."
            )
        }

    print("\n========== SHAP RESULT ==========", flush=True)
    print(shap_result, flush=True)

    # --------------------------------------------------------
    # 4. DECISION ENGINE
    # --------------------------------------------------------

    decision_result = timed_step(
        "4. DECISION ENGINE",
        make_decision,
        cleaned_data
    )

    if not isinstance(decision_result, dict):
        raise ValueError(
            "Decision Engine must return a dictionary."
        )

    print("\n========== DECISION ENGINE RESULT ==========", flush=True)
    print(decision_result, flush=True)

    utilization = decision_result.get(
        "utilization",
        decision_result.get(
            "recommended_pathway",
            prediction
        )
    )

    feasibility = decision_result.get(
        "feasibility",
        decision_result.get("decision_level", "High")
    )

    # --------------------------------------------------------
    # 5. FEASIBILITY SCORE
    # --------------------------------------------------------

    feasibility_score = decision_result.get(
        "feasibility_score",
        decision_result.get(
            "score",
            decision_result.get("feasibility_percentage")
        )
    )

    if isinstance(feasibility_score, str):
        try:
            feasibility_score = float(
                feasibility_score.replace("%", "").strip()
            )
        except ValueError:
            feasibility_score = None

    if not isinstance(feasibility_score, (int, float)):
        feasibility_map = {
            "Very High": 90,
            "High": 80,
            "Medium": 60,
            "Moderate": 60,
            "Low": 40,
            "Very Low": 20
        }

        feasibility_score = feasibility_map.get(
            str(feasibility),
            50
        )

    feasibility_score = max(
        0.0,
        min(100.0, float(feasibility_score))
    )

    print("\n========== FEASIBILITY ==========", flush=True)
    print(f"Level: {feasibility}", flush=True)
    print(f"Score: {feasibility_score:.2f}/100", flush=True)

    # --------------------------------------------------------
    # 6. EXISTING IMPACT ENGINE
    # --------------------------------------------------------

    impact_result = timed_step(
        "5. IMPACT ENGINE",
        calculate_impact,
        quantity_kg=cleaned_data["quantity_kg"],
        utilization=utilization,
        moisture=cleaned_data["moisture"]
    )

    if not isinstance(impact_result, dict):
        raise ValueError(
            "Impact Engine must return a dictionary."
        )

    print("\n========== IMPACT RESULT ==========", flush=True)
    print(impact_result, flush=True)

    # --------------------------------------------------------
    # 7. QUANTITATIVE IMPACT + ARII
    # --------------------------------------------------------

    try:
        quantitative_impact_result = timed_step(
            "6. QUANTITATIVE IMPACT + ARII",
            calculate_quantitative_impact,
            quantity_kg=cleaned_data["quantity_kg"],
            utilization=utilization,
            moisture=cleaned_data["moisture"],
            feasibility_score=feasibility_score
        )

        if not isinstance(quantitative_impact_result, dict):
            raise ValueError(
                "Quantitative Impact Engine returned invalid data."
            )

        print(
            "\n========== QUANTITATIVE IMPACT RESULT ==========",
            flush=True
        )
        print(quantitative_impact_result, flush=True)

    except Exception as error:
        print(
            f"[WARNING] Quantitative Impact failed: {error}",
            flush=True
        )

        quantitative_impact_result = {
            "available": False,
            "error": str(error),
            "base_impact": impact_result,
            "quantitative_metrics": {
                "useful_output_kg": 0,
                "utilization_efficiency": 0
            },
            "arii_breakdown": {
                "economic_value": 0,
                "resource_feasibility": feasibility_score,
                "utilization_efficiency": 0,
                "environmental_benefit": 0
            },
            "arii": 0,
            "arii_category": "Not Available"
        }

    # --------------------------------------------------------
    # 8. PINECONE KNOWLEDGE RETRIEVAL
    # --------------------------------------------------------

    try:
        knowledge_result = timed_step(
            "7. PINECONE KNOWLEDGE RETRIEVAL",
            search_agricultural_knowledge,
            input_data=cleaned_data,
            decision_data=decision_result,
            top_k=5
        )

        if not isinstance(knowledge_result, dict):
            raise ValueError(
                "Knowledge search returned an invalid result."
            )

        print(
            "\n========== PINECONE KNOWLEDGE ==========",
            flush=True
        )

        print(
            "Search success:",
            knowledge_result.get("success", False),
            flush=True
        )

        knowledge_records = knowledge_result.get("results", [])

        print(
            "Records retrieved:",
            len(knowledge_records),
            flush=True
        )

        for index, item in enumerate(knowledge_records, start=1):
            metadata = item.get("metadata", {})

            print(f"\nKnowledge {index}:", flush=True)
            print("ID:", item.get("id", "Not Available"), flush=True)
            print("Score:", item.get("score", 0), flush=True)
            print(
                "Crop:", metadata.get("crop", "Not Available"),
                flush=True
            )
            print(
                "Residue:",
                metadata.get("residue_type", "Not Available"),
                flush=True
            )
            print(
                "Pathway:",
                metadata.get("pathway", "Not Available"),
                flush=True
            )

    except Exception as error:
        print(
            f"[WARNING] Pinecone knowledge search failed: {error}",
            flush=True
        )

        knowledge_result = {
            "query": "",
            "results": [],
            "context": "",
            "success": False,
            "error": str(error)
        }

    # --------------------------------------------------------
    # 9. QWEN / OLLAMA RECOMMENDATION
    # This step may take longer because it waits for the LLM.
    # --------------------------------------------------------

    recommendation_result = timed_step(
        "8. QWEN / OLLAMA RECOMMENDATION",
        generate_recommendation,
        cleaned_data,
        decision_result,
        impact_result,
        knowledge_result
    )

    # Validate before accessing dictionary keys.
    if not isinstance(recommendation_result, dict):
        print(
            "[WARNING] Recommendation returned invalid data.",
            flush=True
        )

        recommendation_result = {
            "pathway": utilization,
            "recommendation": "Recommendation unavailable.",
            "process": [],
            "moisture_advice": "Not Available",
            "expected_product": "Not Available",
            "precautions": [],
            "possible_useful_output": "Not Available",
            "source": "Fallback"
        }

    # Keep the Decision Engine as the source of the pathway.
    recommendation_result["pathway"] = utilization

    print("\n========== RECOMMENDATION RESULT ==========", flush=True)
    print(
        "Pathway:",
        recommendation_result.get("pathway", "Not Available"),
        flush=True
    )
    print(
        "Source:",
        recommendation_result.get("source", "Not Available"),
        flush=True
    )
    print(
        "Recommendation:",
        recommendation_result.get("recommendation", "Not Available"),
        flush=True
    )

    # --------------------------------------------------------
    # 10. BUILD FINAL RESULT
    # --------------------------------------------------------

    result = {
        "input": cleaned_data,

        "prediction": {
            "pathway": prediction,
            "confidence": confidence,
            "confidence_percentage": confidence_percentage,
            "probabilities": probabilities,
            "top_predictions": top_predictions
        },

        "shap": shap_result,

        "decision": {
            "utilization": utilization,
            "feasibility": feasibility,
            "feasibility_score": feasibility_score,
            **decision_result
        },

        "recommendation": recommendation_result,

        "impact": {
            **impact_result,
            "estimated_value": impact_result.get(
                "estimated_value", 0
            ),
            "co2_reduction": impact_result.get(
                "co2_reduction", 0
            )
        },

        "quantitative_impact": quantitative_impact_result,

        "knowledge": knowledge_result
    }

    # --------------------------------------------------------
    # 11. FINAL SUMMARY
    # --------------------------------------------------------

    quantitative_metrics = quantitative_impact_result.get(
        "quantitative_metrics", {}
    )

    arii_breakdown = quantitative_impact_result.get(
        "arii_breakdown", {}
    )

    total_elapsed = time.perf_counter() - pipeline_start

    print("\n" + "=" * 65, flush=True)
    print("CropValor - FINAL ANALYSIS SUMMARY", flush=True)
    print("=" * 65, flush=True)

    print("Crop:", cleaned_data.get("crop", "Unknown"), flush=True)
    print("ANN prediction:", prediction, flush=True)
    print("Selected utilization:", utilization, flush=True)
    print("Feasibility:", feasibility, flush=True)
    print(f"Feasibility score: {feasibility_score:.2f}/100", flush=True)

    print(
        "Estimated value: ₹",
        impact_result.get("estimated_value", 0),
        flush=True
    )

    print(
        "CO2 reduction estimate:",
        impact_result.get("co2_reduction", 0),
        "kg",
        flush=True
    )

    print(
        "Useful output:",
        quantitative_metrics.get("useful_output_kg", 0),
        "kg",
        flush=True
    )

    print(
        "Utilization efficiency:",
        quantitative_metrics.get("utilization_efficiency", 0),
        "%",
        flush=True
    )

    print(
        "ARII:",
        quantitative_impact_result.get("arii", 0),
        "/100",
        flush=True
    )

    print(
        "ARII category:",
        quantitative_impact_result.get(
            "arii_category", "Not Available"
        ),
        flush=True
    )

    print(
        "Pinecone available:",
        knowledge_result.get("success", False),
        flush=True
    )

    print(
        "Knowledge records:",
        len(knowledge_result.get("results", [])),
        flush=True
    )

    print(
        "Recommendation source:",
        recommendation_result.get("source", "Not Available"),
        flush=True
    )

    print(
        f"\nTOTAL PIPELINE TIME: {total_elapsed:.2f} seconds",
        flush=True
    )

    print(
        "CropValor - ANALYSIS COMPLETED",
        flush=True
    )
    print("=" * 65 + "\n", flush=True)

    return result


# ============================================================
# DIRECT ENGINE TEST
# ============================================================

if __name__ == "__main__":

    test_data = {
        "crop": "Rice",
        "residue_type": "Straw",
        "quantity_kg": 1000,
        "moisture": 20,
        "location": "Gujarat",
        "disposal_method": "Burning",
        "crop_type": "Rice",
        "moisture_pct": 20,
        "storage_available": "Yes",
        "transport_available": "Yes",
        "equipment_available": "Yes",
        "budget_inr": 20000,
        "distance_km": 10
    }

    print(
        "\nRunning CropValor engine directly...",
        flush=True
    )

    try:
        final_result = analyze_residue(test_data)

        print("\n========== TEST RESULT ==========", flush=True)
        print(
            "Prediction:",
            final_result["prediction"]["pathway"],
            flush=True
        )
        print(
            "Recommendation:",
            final_result["recommendation"].get(
                "recommendation", "Not Available"
            ),
            flush=True
        )
        print(
            "\nDirect engine test completed successfully.",
            flush=True
        )

    except Exception:
        print(
            "\n========== ENGINE TEST FAILED ==========",
            flush=True
        )
        traceback.print_exc()
