# ============================================================
# CropValor
# AI RECOMMENDATION ENGINE
# Qwen 2.5 + Ollama + Pinecone Knowledge
# ============================================================

import json
import re
import requests
from typing import Any, Dict


# ============================================================
# OLLAMA CONFIGURATION
# ============================================================

OLLAMA_URL = "http://localhost:11434/api/generate"

OLLAMA_TAGS_URL = "http://localhost:11434/api/tags"

OLLAMA_MODEL = "qwen2.5:1.5b-instruct"

OLLAMA_TIMEOUT = 300


# ============================================================
# PATHWAY NORMALIZATION
# ============================================================

PATHWAY_MAP = {
    "biochar": "Biochar",

    "composting": "Composting",

    "mulching": "Mulching",

    "biomass fuel": "Biomass Fuel",

    "biomassfuel": "Biomass Fuel",

    "briquette": "Briquette Production",

    "briquettes": "Briquette Production",

    "briquette production": "Briquette Production",

    "pellet": "Pellet Production",

    "pellets": "Pellet Production",

    "pellet production": "Pellet Production",

    "animal bedding": "Animal Bedding",

    "animalbedding": "Animal Bedding",
}


# ============================================================
# SAFE VALUE HELPER
# ============================================================

def safe(value: Any, default: str = "Not Available") -> Any:

    if value is None:
        return default

    if isinstance(value, str) and value.strip() == "":
        return default

    return value


# ============================================================
# NORMALIZE PATHWAY
# ============================================================

def normalize_pathway(pathway: Any) -> str:

    if pathway is None:
        return "Unknown"

    text = str(pathway).strip()

    if not text:
        return "Unknown"

    key = text.lower()

    return PATHWAY_MAP.get(key, text)


# ============================================================
# OLLAMA AVAILABILITY
# ============================================================

def check_ollama_available() -> bool:

    try:

        response = requests.get(
            OLLAMA_TAGS_URL,
            timeout=10
        )

        if response.status_code != 200:

            print(
                "[OLLAMA] Ollama server responded with status:",
                response.status_code
            )

            return False

        return True

    except requests.RequestException as error:

        print(
            "[OLLAMA] Ollama server unavailable:",
            str(error)
        )

        return False


# ============================================================
# GET INSTALLED OLLAMA MODELS
# ============================================================

def get_ollama_models():

    try:

        response = requests.get(
            OLLAMA_TAGS_URL,
            timeout=10
        )

        if response.status_code != 200:

            return []

        data = response.json()

        models = []

        for model in data.get("models", []):

            name = model.get("name")

            if name:
                models.append(name)

        return models

    except Exception as error:

        print(
            "[OLLAMA] Could not retrieve installed models:",
            str(error)
        )

        return []


# ============================================================
# SELECT AVAILABLE MODEL
# ============================================================

def select_ollama_model():

    models = get_ollama_models()

    print(
        "[OLLAMA] Installed models:",
        models
    )

    if OLLAMA_MODEL in models:

        print(
            "[OLLAMA] Using model:",
            OLLAMA_MODEL
        )

        return OLLAMA_MODEL

    # --------------------------------------------------------
    # Fallback model selection
    # --------------------------------------------------------

    preferred_models = [
        "qwen2.5:3b",
        "qwen2.5:1.5b-instruct",
        "qwen2.5:1.5b",
    ]

    for model in preferred_models:

        if model in models:

            print(
                "[OLLAMA] Requested model unavailable."
            )

            print(
                "[OLLAMA] Using fallback model:",
                model
            )

            return model

    if models:

        print(
            "[OLLAMA] Using first available model:",
            models[0]
        )

        return models[0]

    return None


# ============================================================
# EXTRACT JSON FROM QWEN RESPONSE
# ============================================================

def extract_json(text: str) -> Dict[str, Any]:

    if not text:

        raise ValueError(
            "Empty response received from Qwen."
        )

    text = text.strip()

    # --------------------------------------------------------
    # Direct JSON
    # --------------------------------------------------------

    try:

        data = json.loads(text)

        if isinstance(data, dict):

            return data

    except json.JSONDecodeError:

        pass

    # --------------------------------------------------------
    # Remove markdown code fences
    # --------------------------------------------------------

    cleaned = re.sub(
        r"```json\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    cleaned = re.sub(
        r"```\s*",
        "",
        cleaned
    )

    cleaned = cleaned.strip()

    try:

        data = json.loads(cleaned)

        if isinstance(data, dict):

            return data

    except json.JSONDecodeError:

        pass

    # --------------------------------------------------------
    # Search JSON object inside text
    # --------------------------------------------------------

    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start != -1 and end != -1 and end > start:

        candidate = cleaned[start:end + 1]

        try:

            data = json.loads(candidate)

            if isinstance(data, dict):

                return data

        except json.JSONDecodeError:

            pass

    raise ValueError(
        "Could not extract valid JSON from Qwen response."
    )


# ============================================================
# NORMALIZE LIST
# ============================================================

def normalize_list(value: Any):

    if value is None:

        return []

    if isinstance(value, list):

        return [
            str(item).strip()
            for item in value
            if str(item).strip()
        ]

    if isinstance(value, str):

        value = value.strip()

        if not value:

            return []

        return [value]

    return [str(value)]


# ============================================================
# BUILD FALLBACK RECOMMENDATION
# ============================================================

def build_fallback_recommendation(
    input_data: Dict[str, Any],
    decision_data: Dict[str, Any],
    impact_data: Dict[str, Any],
    knowledge_context: str = "",
) -> Dict[str, Any]:

    selected_pathway = normalize_pathway(
        decision_data.get(
            "recommended_pathway",
            decision_data.get(
                "utilization",
                "Unknown"
            )
        )
    )

    crop = safe(
        input_data.get(
            "crop_type",
            input_data.get("crop")
        )
    )

    residue = safe(
        input_data.get("residue_type")
    )

    moisture = safe(
        input_data.get(
            "moisture_pct",
            input_data.get("moisture")
        )
    )

    equipment = safe(
        input_data.get(
            "equipment_available"
        )
    )

    storage = safe(
        input_data.get(
            "storage_available"
        )
    )

    transport = safe(
        input_data.get(
            "transport_available"
        )
    )

    if str(equipment).lower() == "yes":

        equipment_advice = (
            "Suitable processing equipment is available "
            "according to the provided input."
        )

    else:

        equipment_advice = (
            "Processing equipment is not available "
            "according to the provided input, so local "
            "rental or processing services may be considered."
        )

    if str(storage).lower() == "yes":

        storage_advice = (
            "Store the residue in a dry and protected location "
            "until processing."
        )

    else:

        storage_advice = (
            "Suitable storage is not available according to "
            "the provided input, so temporary protected storage "
            "should be arranged before processing."
        )

    if str(transport).lower() == "yes":

        transport_advice = (
            "Transport is available according to the provided input."
        )

    else:

        transport_advice = (
            "Transport is not available according to the provided "
            "input, so a local transport arrangement may be needed."
        )

    return {

        "pathway": selected_pathway,

        "source": "Fallback Recommendation",

        "recommendation": (
            f"The recommended pathway for {crop} {residue} "
            f"is {selected_pathway}. Follow the practical "
            f"processing requirements for this pathway and "
            f"consider the provided moisture level of {moisture}%."
        ),

        "process": [
            f"Collect and prepare the {residue} residue.",
            "Check and manage moisture before processing.",
            equipment_advice,
            storage_advice,
            transport_advice,
            f"Process the residue using the {selected_pathway} pathway.",
        ],

        "moisture_advice": (
            f"The reported moisture level is {moisture}%. "
            "Moisture should be managed according to the "
            "requirements of the selected processing pathway."
        ),

        "expected_product": (
            f"The expected output is a useful product from "
            f"{selected_pathway} processing of the residue."
        ),

        "precautions": [
            "Follow appropriate safety procedures during processing.",
            "Keep the residue protected from excessive moisture.",
            "Use suitable equipment and operating conditions.",
        ],

        "possible_useful_output": (
            "Useful output depends on processing conditions, "
            "residue quality, and the selected pathway."
        ),
    }


# ============================================================
# BUILD QWEN PROMPT
# ============================================================

def build_recommendation_prompt(
    input_data: Dict[str, Any],
    decision_data: Dict[str, Any],
    impact_data: Dict[str, Any],
    knowledge_context: str = "",
) -> str:

    # --------------------------------------------------------
    # Farmer input
    # --------------------------------------------------------

    crop = safe(
        input_data.get(
            "crop_type",
            input_data.get("crop")
        )
    )

    residue = safe(
        input_data.get("residue_type")
    )

    quantity = safe(
        input_data.get("quantity_kg")
    )

    moisture = safe(
        input_data.get(
            "moisture_pct",
            input_data.get("moisture")
        )
    )

    location = safe(
        input_data.get("location")
    )

    disposal_method = safe(
        input_data.get("disposal_method")
    )

    storage_available = safe(
        input_data.get("storage_available")
    )

    transport_available = safe(
        input_data.get("transport_available")
    )

    equipment_available = safe(
        input_data.get("equipment_available")
    )

    budget = safe(
        input_data.get("budget_inr")
    )

    distance = safe(
        input_data.get("distance_km")
    )

    # --------------------------------------------------------
    # Decision Engine
    # --------------------------------------------------------

    selected_pathway = normalize_pathway(
        decision_data.get(
            "recommended_pathway",
            decision_data.get(
                "utilization",
                "Unknown"
            )
        )
    )

    feasibility = safe(
        decision_data.get("feasibility")
    )

    feasibility_score = safe(
        decision_data.get(
            "feasibility_score",
            decision_data.get(
                "score"
            )
        )
    )

    reasoning = decision_data.get(
        "reasoning",
        []
    )

    if isinstance(reasoning, list):

        reasoning_text = "\n".join(
            f"- {item}"
            for item in reasoning
        )

    else:

        reasoning_text = str(reasoning)

    # --------------------------------------------------------
    # Impact
    # --------------------------------------------------------

    estimated_value = safe(
        impact_data.get("estimated_value")
    )

    estimated_cost = safe(
        impact_data.get("estimated_cost")
    )

    net_profit = safe(
        impact_data.get("net_profit")
    )

    co2_reduction = safe(
        impact_data.get("co2_reduction")
    )

    # --------------------------------------------------------
    # Pinecone context
    # --------------------------------------------------------

    if knowledge_context and str(
        knowledge_context
    ).strip():

        knowledge_section = f"""
============================================================
AGRICULTURAL KNOWLEDGE CONTEXT
============================================================

The following information was retrieved from the agricultural
knowledge database.

Use this information only as supporting factual context.

Do NOT blindly copy unrelated information.

Prefer knowledge that matches:

- Crop: {crop}
- Residue: {residue}
- Selected pathway: {selected_pathway}

Retrieved knowledge:

{knowledge_context}

============================================================
KNOWLEDGE USAGE RULES
============================================================

1. Use relevant knowledge to improve practical advice.
2. Prefer matching crop + residue + pathway information.
3. Do not use irrelevant records just because they were retrieved.
4. Do not mention Pinecone, vector database, embeddings, retrieval,
   knowledge database, or internal AI systems to the farmer.
5. Do not invent information that is not supported by the farmer
   input or the retrieved agricultural knowledge.
6. Do not copy IDs, similarity scores, or database metadata into
   the farmer-facing answer.
"""

    else:

        knowledge_section = """
============================================================
AGRICULTURAL KNOWLEDGE CONTEXT
============================================================

No additional agricultural knowledge was available.

Use only the farmer input, Decision Engine information,
and Impact Engine information.

Do not invent unsupported technical details.
"""

    # --------------------------------------------------------
    # FINAL PROMPT
    # --------------------------------------------------------

    prompt = f"""
You are the agricultural recommendation assistant inside
CropValor.

Your job is to provide a practical, clear and farmer-friendly
recommendation for crop residue utilization.

============================================================
FARMER INPUT
============================================================

Crop: {crop}
Residue Type: {residue}
Residue Quantity: {quantity} kg
Moisture: {moisture}%
Location: {location}
Current Disposal Method: {disposal_method}

Storage Available: {storage_available}
Transport Available: {transport_available}
Equipment Available: {equipment_available}

Budget: Rs. {budget}
Processing Distance: {distance} km

============================================================
DECISION ENGINE
============================================================

Selected Pathway: {selected_pathway}

Feasibility: {feasibility}
Feasibility Score: {feasibility_score}

Decision Reasoning:
{reasoning_text}

============================================================
IMPACT ENGINE
============================================================

Estimated Value: Rs. {estimated_value}
Estimated Cost: Rs. {estimated_cost}
Estimated Net Profit: Rs. {net_profit}
Estimated CO2 Reduction: {co2_reduction} kg

{knowledge_section}

============================================================
CRITICAL INPUT CONSISTENCY RULES
============================================================

These rules are mandatory.

1. NEVER contradict the farmer's input.

2. Equipment:
   - If Equipment Available = Yes, NEVER say or imply that
     equipment is unavailable.
   - If Equipment Available = No, you may suggest rental,
     local processing services, or suitable external facilities
     when appropriate.
   - Do not assume that "equipment available" means a specific
     machine is available unless the input explicitly says so.

3. Storage:
   - If Storage Available = Yes, NEVER say that storage is
     unavailable.
   - If Storage Available = No, explain that protected storage
     should be arranged if storage is required.

4. Transport:
   - If Transport Available = Yes, NEVER say that transport
     is unavailable.
   - If Transport Available = No, transportation arrangements
     may be suggested when required.

5. Budget:
   - Respect the provided budget.
   - Do not claim that a specific investment is affordable
     unless supported by the provided information.

6. Moisture:
   - Respect the actual moisture value.
   - Do not invent a different moisture percentage.
   - Do not claim that the residue is dry or wet unless supported
     by the input or relevant knowledge.

7. Quantity:
   - Respect the actual residue quantity.
   - Do not invent a different quantity.

8. Location:
   - Respect the provided location.
   - Do not invent local facilities, companies, buyers,
     processing centers, or market prices.

9. Decision Engine:
   - The selected pathway MUST remain exactly:
     {selected_pathway}
   - You are NOT allowed to change the pathway.
   - Do not recommend another pathway as the final pathway.

10. Pinecone knowledge:
   - Use it only as supporting agricultural knowledge.
   - Do not blindly combine unrelated records.
   - Prefer information matching the selected pathway,
     crop, and residue.

11. Unsupported claims:
   - Do not guarantee crop yield improvement.
   - Do not guarantee profit.
   - Do not guarantee soil improvement.
   - Do not claim exact output unless supported by provided
     information or retrieved knowledge.
   - Use cautious wording for estimated outcomes.

12. Farmer-friendly language:
   - Keep the recommendation practical.
   - Avoid unnecessary technical AI terminology.
   - Do not mention internal AI architecture.

============================================================
RECOMMENDATION TASK
============================================================

Generate a practical recommendation for the farmer.

The recommendation must explain:

1. Why the selected pathway is suitable based on the
   available information.

2. Practical preparation steps.

3. Moisture handling.

4. Equipment requirements.

5. Storage requirements.

6. Transport considerations.

7. Expected product/output.

8. Important precautions.

9. Possible useful output or benefit.

Do not make unsupported promises.

============================================================
OUTPUT FORMAT
============================================================

Return ONLY valid JSON.

Do not use markdown.

Use exactly this structure:

{{
    "pathway": "{selected_pathway}",
    "recommendation": "Short farmer-friendly recommendation",
    "process": [
        "Step 1",
        "Step 2",
        "Step 3"
    ],
    "moisture_advice": "Moisture-related practical advice",
    "expected_product": "Expected product or output",
    "precautions": [
        "Precaution 1",
        "Precaution 2"
    ],
    "possible_useful_output": "Possible useful output or benefit"
}}

Remember:

The pathway MUST remain "{selected_pathway}".

Never contradict the farmer's actual inputs.
"""

    return prompt


# ============================================================
# VALIDATE QWEN OUTPUT AGAINST INPUT
# ============================================================

def validate_recommendation_consistency(
    recommendation: Dict[str, Any],
    input_data: Dict[str, Any],
    selected_pathway: str,
) -> Dict[str, Any]:

    # --------------------------------------------------------
    # Force pathway from Decision Engine
    # --------------------------------------------------------

    recommendation["pathway"] = selected_pathway

    # --------------------------------------------------------
    # Convert all farmer-facing text to one string
    # --------------------------------------------------------

    text_parts = []

    for key, value in recommendation.items():

        if key == "pathway":
            continue

        if isinstance(value, list):

            text_parts.extend(
                str(item)
                for item in value
            )

        else:

            text_parts.append(
                str(value)
            )

    combined_text = " ".join(
        text_parts
    ).lower()

    # --------------------------------------------------------
    # Input states
    # --------------------------------------------------------

    equipment = str(
        input_data.get(
            "equipment_available",
            ""
        )
    ).strip().lower()

    storage = str(
        input_data.get(
            "storage_available",
            ""
        )
    ).strip().lower()

    transport = str(
        input_data.get(
            "transport_available",
            ""
        )
    ).strip().lower()

    # --------------------------------------------------------
    # Detect contradictory statements
    # --------------------------------------------------------

    equipment_negative_phrases = [
        "equipment is unavailable",
        "equipment unavailable",
        "equipment is not available",
        "equipment not available",
        "lack of equipment",
        "lack of processing equipment",
        "equipment is a concern",
        "equipment availability is a concern",
        "equipment may not be available",
        "without equipment",
    ]

    storage_negative_phrases = [
        "storage is unavailable",
        "storage unavailable",
        "storage is not available",
        "storage not available",
        "lack of storage",
        "no storage available",
    ]

    transport_negative_phrases = [
        "transport is unavailable",
        "transport unavailable",
        "transport is not available",
        "transport not available",
        "lack of transport",
        "no transport available",
    ]

    # --------------------------------------------------------
    # Equipment = Yes
    # --------------------------------------------------------

    if equipment == "yes":

        contradiction_found = any(
            phrase in combined_text
            for phrase in equipment_negative_phrases
        )

        if contradiction_found:

            print(
                "[QWEN VALIDATION] Contradictory equipment "
                "statement detected. Removing generated "
                "recommendation and using safe fallback."
            )

            recommendation = {
                "pathway": selected_pathway,
                "recommendation": (
                    "The selected pathway is suitable based "
                    "on the current decision analysis. "
                    "The provided input indicates that "
                    "equipment is available for processing."
                ),
                "process": [
                    "Collect and prepare the residue.",
                    "Manage the residue moisture before processing.",
                    "Use the available suitable processing equipment.",
                    "Process the residue using the selected pathway.",
                    "Store the processed product appropriately.",
                ],
                "moisture_advice": (
                    "Manage moisture according to the processing "
                    "requirements of the selected pathway."
                ),
                "expected_product": (
                    f"Useful output from {selected_pathway} processing."
                ),
                "precautions": [
                    "Follow appropriate processing safety procedures.",
                    "Protect the residue from excessive moisture.",
                ],
                "possible_useful_output": (
                    "The processed residue can provide a useful "
                    "product depending on processing conditions."
                ),
            }

    # --------------------------------------------------------
    # Storage = Yes
    # --------------------------------------------------------

    if storage == "yes":

        contradiction_found = any(
            phrase in combined_text
            for phrase in storage_negative_phrases
        )

        if contradiction_found:

            print(
                "[QWEN VALIDATION] Contradictory storage "
                "statement detected."
            )

            recommendation["process"] = normalize_list(
                recommendation.get("process")
            )

            recommendation["process"] = [
                item
                for item in recommendation["process"]
                if not any(
                    phrase in item.lower()
                    for phrase in storage_negative_phrases
                )
            ]

            recommendation["process"].append(
                "Store the residue in the available suitable storage area."
            )

    # --------------------------------------------------------
    # Transport = Yes
    # --------------------------------------------------------

    if transport == "yes":

        contradiction_found = any(
            phrase in combined_text
            for phrase in transport_negative_phrases
        )

        if contradiction_found:

            print(
                "[QWEN VALIDATION] Contradictory transport "
                "statement detected."
            )

            recommendation["process"] = normalize_list(
                recommendation.get("process")
            )

            recommendation["process"] = [
                item
                for item in recommendation["process"]
                if not any(
                    phrase in item.lower()
                    for phrase in transport_negative_phrases
                )
            ]

            recommendation["process"].append(
                "Use the available transport arrangement for residue movement."
            )

    return recommendation


# ============================================================
# NORMALIZE QWEN RECOMMENDATION
# ============================================================

def normalize_recommendation(
    recommendation: Dict[str, Any],
    selected_pathway: str,
) -> Dict[str, Any]:

    normalized = {}

    normalized["pathway"] = selected_pathway

    normalized["recommendation"] = str(
        recommendation.get(
            "recommendation",
            "No recommendation generated."
        )
    ).strip()

    normalized["process"] = normalize_list(
        recommendation.get("process")
    )

    normalized["moisture_advice"] = str(
        recommendation.get(
            "moisture_advice",
            "Follow suitable moisture handling practices."
        )
    ).strip()

    normalized["expected_product"] = str(
        recommendation.get(
            "expected_product",
            "Useful product from the selected pathway."
        )
    ).strip()

    normalized["precautions"] = normalize_list(
        recommendation.get("precautions")
    )

    normalized["possible_useful_output"] = str(
        recommendation.get(
            "possible_useful_output",
            "Useful output depends on residue quality "
            "and processing conditions."
        )
    ).strip()

    return normalized


# ============================================================
# GENERATE RECOMMENDATION
# ============================================================

def generate_recommendation(
    input_data: Dict[str, Any],
    decision_data: Dict[str, Any],
    impact_data: Dict[str, Any],
    knowledge_context: str = "",
) -> Dict[str, Any]:

    # --------------------------------------------------------
    # Selected pathway MUST come from Decision Engine
    # --------------------------------------------------------

    selected_pathway = normalize_pathway(
        decision_data.get(
            "recommended_pathway",
            decision_data.get(
                "utilization",
                "Unknown"
            )
        )
    )

    print(
        "\n============================================================"
    )

    print(
        "[RECOMMENDATION ENGINE]"
    )

    print(
        "Selected pathway from Decision Engine:",
        selected_pathway
    )

    print(
        "============================================================"
    )

    # --------------------------------------------------------
    # Pinecone status
    # --------------------------------------------------------

    knowledge_available = bool(
        knowledge_context and
        str(knowledge_context).strip()
    )

    print(
        "[QWEN] Pinecone knowledge available:",
        knowledge_available
    )

    if knowledge_available:

        # Estimate number of records from context.
        # This is only a display message.
        print(
            "[QWEN] Pinecone context supplied to Qwen."
        )

    else:

        print(
            "[QWEN] No Pinecone context supplied."
        )

    # --------------------------------------------------------
    # Check Ollama
    # --------------------------------------------------------

    if not check_ollama_available():

        print(
            "[QWEN] Ollama unavailable."
        )

        fallback = build_fallback_recommendation(
            input_data=input_data,
            decision_data=decision_data,
            impact_data=impact_data,
            knowledge_context=knowledge_context,
        )

        fallback = normalize_recommendation(
            fallback,
            selected_pathway
        )

        fallback = validate_recommendation_consistency(
            fallback,
            input_data,
            selected_pathway
        )

        fallback["source"] = (
            "Fallback Recommendation"
        )

        return fallback

    # --------------------------------------------------------
    # Select model
    # --------------------------------------------------------

    model = select_ollama_model()

    if not model:

        print(
            "[QWEN] No Ollama model available."
        )

        fallback = build_fallback_recommendation(
            input_data=input_data,
            decision_data=decision_data,
            impact_data=impact_data,
            knowledge_context=knowledge_context,
        )

        fallback = normalize_recommendation(
            fallback,
            selected_pathway
        )

        fallback = validate_recommendation_consistency(
            fallback,
            input_data,
            selected_pathway
        )

        fallback["source"] = (
            "Fallback Recommendation"
        )

        return fallback

    # --------------------------------------------------------
    # Build prompt
    # --------------------------------------------------------

    prompt = build_recommendation_prompt(
        input_data=input_data,
        decision_data=decision_data,
        impact_data=impact_data,
        knowledge_context=knowledge_context,
    )

    # --------------------------------------------------------
    # Qwen request
    # --------------------------------------------------------

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0.2
        }
    }

    print(
        "\n============================================================"
    )

    print(
        "[QWEN] Sending recommendation request..."
    )

    print(
        "[QWEN] Model:",
        model
    )

    print(
        "============================================================"
    )

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=OLLAMA_TIMEOUT
        )

        response.raise_for_status()

        response_data = response.json()

        raw_response = response_data.get(
            "response",
            ""
        )

        if not raw_response:

            raise ValueError(
                "Qwen returned an empty response."
            )

        # ----------------------------------------------------
        # Parse JSON
        # ----------------------------------------------------

        recommendation = extract_json(
            raw_response
        )

        # ----------------------------------------------------
        # Normalize
        # ----------------------------------------------------

        recommendation = normalize_recommendation(
            recommendation,
            selected_pathway
        )

        # ----------------------------------------------------
        # Validate against farmer input
        # ----------------------------------------------------

        recommendation = validate_recommendation_consistency(
            recommendation,
            input_data,
            selected_pathway
        )

        # ----------------------------------------------------
        # Final pathway enforcement
        # ----------------------------------------------------

        recommendation["pathway"] = (
            selected_pathway
        )

        # ----------------------------------------------------
        # Metadata
        # ----------------------------------------------------

        recommendation["source"] = (
            "Ollama LLM"
        )

        recommendation["knowledge_used"] = (
            knowledge_available
        )

        print(
            "[QWEN] Recommendation generated successfully."
        )

        return recommendation

    except Exception as error:

        print(
            "[QWEN] Recommendation generation failed:"
        )

        print(
            str(error)
        )

        print(
            "[QWEN] Using fallback recommendation."
        )

        fallback = build_fallback_recommendation(
            input_data=input_data,
            decision_data=decision_data,
            impact_data=impact_data,
            knowledge_context=knowledge_context,
        )

        fallback = normalize_recommendation(
            fallback,
            selected_pathway
        )

        fallback = validate_recommendation_consistency(
            fallback,
            input_data,
            selected_pathway
        )

        fallback["source"] = (
            "Fallback Recommendation"
        )

        fallback["knowledge_used"] = (
            knowledge_available
        )

        return fallback


# ============================================================
# TRANSLATION SUPPORT
# ============================================================

def translate_recommendation(
    recommendation_data: Dict[str, Any],
    language: str = "Hindi",
) -> Dict[str, Any]:

    """
    Translate recommendation text into the requested language.

    This function keeps the original pathway and structure.
    """

    if not recommendation_data:

        return recommendation_data

    language = str(
        language
    ).strip()

    # --------------------------------------------------------
    # English does not require translation
    # --------------------------------------------------------

    if language.lower() in [
        "english",
        "en",
    ]:

        return recommendation_data

    # --------------------------------------------------------
    # Check Ollama
    # --------------------------------------------------------

    if not check_ollama_available():

        return recommendation_data

    model = select_ollama_model()

    if not model:

        return recommendation_data

    # --------------------------------------------------------
    # Build translation prompt
    # --------------------------------------------------------

    source_data = dict(
        recommendation_data
    )

    pathway = source_data.get(
        "pathway",
        "Unknown"
    )

    source_data.pop(
        "source",
        None
    )

    source_data.pop(
        "knowledge_used",
        None
    )

    prompt = f"""
Translate the following farmer recommendation into {language}.

Keep the meaning practical and simple.

Do not change:
- pathway
- numbers
- quantities
- percentages
- costs
- technical meaning

Do not add new information.

Return ONLY valid JSON using the same structure.

Selected pathway:
{pathway}

Recommendation:
{json.dumps(source_data, ensure_ascii=False)}
"""

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0.1
        }
    }

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=OLLAMA_TIMEOUT
        )

        response.raise_for_status()

        response_data = response.json()

        raw_response = response_data.get(
            "response",
            ""
        )

        translated = extract_json(
            raw_response
        )

        translated["pathway"] = pathway

        if "source" in recommendation_data:

            translated["source"] = (
                recommendation_data["source"]
            )

        if "knowledge_used" in recommendation_data:

            translated["knowledge_used"] = (
                recommendation_data["knowledge_used"]
            )

        return translated

    except Exception as error:

        print(
            "[TRANSLATION] Translation failed:",
            str(error)
        )

        return recommendation_data


# ============================================================
# SIMPLE TEXT TRANSLATION
# ============================================================

def translate_recommendation_text(
    text: str,
    language: str = "Hindi",
) -> str:

    if not text:

        return text

    if language.lower() in [
        "english",
        "en",
    ]:

        return text

    if not check_ollama_available():

        return text

    model = select_ollama_model()

    if not model:

        return text

    prompt = f"""
Translate the following agricultural recommendation
into {language}.

Keep the translation simple and farmer-friendly.

Do not add or remove information.

Text:

{text}
"""

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1
        }
    }

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=OLLAMA_TIMEOUT
        )

        response.raise_for_status()

        data = response.json()

        translated_text = data.get(
            "response",
            ""
        ).strip()

        if translated_text:

            return translated_text

        return text

    except Exception as error:

        print(
            "[TRANSLATION] Text translation failed:",
            str(error)
        )

        return text


# ============================================================
# LOCAL TEST
# ============================================================

if __name__ == "__main__":

    print(
        "\n============================================================"
    )

    print(
        "CropValor - RECOMMENDATION ENGINE TEST"
    )

    print(
        "============================================================"
    )

    test_input = {

        "crop": "Rice",

        "crop_type": "Rice",

        "residue_type": "Straw",

        "quantity_kg": 1000.0,

        "moisture": 20.0,

        "moisture_pct": 20.0,

        "location": "Gujarat",

        "disposal_method": "Burning",

        "storage_available": "Yes",

        "transport_available": "Yes",

        "equipment_available": "Yes",

        "budget_inr": 20000.0,

        "distance_km": 10.0,
    }

    test_decision = {

        "recommended_pathway": "Biochar",

        "utilization": "Biochar",

        "feasibility": "Low",

        "feasibility_score": 40.0,

        "reasoning": [
            "Moderate moisture can be handled for biochar processing.",
            "Equipment availability supports processing."
        ]
    }

    test_impact = {

        "estimated_value": 25000.0,

        "estimated_cost": 7500.0,

        "net_profit": 17500.0,

        "co2_reduction": 1300.0
    }

    test_knowledge = """
Rice Straw Biochar:

Rice straw can be processed into biochar using a controlled
thermal conversion process.

The residue should be prepared properly before processing.
Moisture should be managed before thermal conversion.

Suitable equipment is required for controlled processing.

The produced biochar can be considered for soil amendment
applications depending on local agricultural conditions.

Proper storage and handling should be maintained.
"""

    result = generate_recommendation(
        input_data=test_input,
        decision_data=test_decision,
        impact_data=test_impact,
        knowledge_context=test_knowledge,
    )

    print(
        "\n============================================================"
    )

    print(
        "FINAL RECOMMENDATION"
    )

    print(
        "============================================================"
    )

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )