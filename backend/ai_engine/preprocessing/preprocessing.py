# ==========================================
# CropValor - INPUT PREPROCESSING
# ==========================================

def preprocess_input(data):
    """
    Clean and validate CropValor input.

    This preprocessing supports the fields required
    by the ANN model and the main AI pipeline.
    """

    # ======================================
    # REQUIRED FIELDS
    # ======================================

    required_fields = [
        "crop",
        "residue_type",
        "quantity_kg",
        "moisture",
        "location",
        "storage_available",
        "transport_available",
        "equipment_available",
        "budget_inr",
        "distance_km"
    ]


    # ======================================
    # CHECK REQUIRED FIELDS
    # ======================================

    for field in required_fields:

        if field not in data:
            raise ValueError(
                f"Missing required field: {field}"
            )


    # ======================================
    # CLEAN TEXT VALUES
    # ======================================

    crop = str(
        data["crop"]
    ).strip().title()

    residue_type = str(
        data["residue_type"]
    ).strip().title()

    location = str(
        data["location"]
    ).strip().title()


    # ======================================
    # AVAILABILITY VALUES
    # ======================================

    storage_available = str(
        data["storage_available"]
    ).strip().title()

    transport_available = str(
        data["transport_available"]
    ).strip().title()

    equipment_available = str(
        data["equipment_available"]
    ).strip().title()


    valid_availability = [
        "Yes",
        "No"
    ]


    if storage_available not in valid_availability:
        raise ValueError(
            "Storage availability must be Yes or No."
        )


    if transport_available not in valid_availability:
        raise ValueError(
            "Transport availability must be Yes or No."
        )


    if equipment_available not in valid_availability:
        raise ValueError(
            "Equipment availability must be Yes or No."
        )


    # ======================================
    # CONVERT NUMERIC VALUES
    # ======================================

    try:

        quantity_kg = float(
            data["quantity_kg"]
        )

        moisture = float(
            data["moisture"]
        )

        budget_inr = float(
            data["budget_inr"]
        )

        distance_km = float(
            data["distance_km"]
        )

    except (ValueError, TypeError):

        raise ValueError(
            "Quantity, moisture, budget and distance "
            "must be numeric."
        )


    # ======================================
    # VALIDATE QUANTITY
    # ======================================

    if quantity_kg <= 0:

        raise ValueError(
            "Residue quantity must be greater than 0."
        )


    # ======================================
    # VALIDATE MOISTURE
    # ======================================

    if moisture < 0 or moisture > 100:

        raise ValueError(
            "Moisture must be between 0 and 100."
        )


    # ======================================
    # VALIDATE BUDGET
    # ======================================

    if budget_inr < 0:

        raise ValueError(
            "Budget cannot be negative."
        )


    # ======================================
    # VALIDATE DISTANCE
    # ======================================

    if distance_km < 0:

        raise ValueError(
            "Distance cannot be negative."
        )


    # ======================================
    # RETURN CLEANED DATA
    # ======================================

    return {

        # Main application fields
        "crop": crop,

        "residue_type": residue_type,

        "quantity_kg": quantity_kg,

        "moisture": moisture,

        "location": location,


        # ANN fields
        "crop_type": crop,

        "moisture_pct": moisture,

        "storage_available": storage_available,

        "transport_available": transport_available,

        "equipment_available": equipment_available,

        "budget_inr": budget_inr,

        "distance_km": distance_km,


        # Optional application field
        "disposal_method": str(
            data.get(
                "disposal_method",
                "Not Specified"
            )
        ).strip().title()
    }