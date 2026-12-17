# ==========================================
# CropValor - IMPACT ENGINE
# ==========================================


def calculate_impact(
    quantity_kg,
    utilization,
    moisture
):
    """
    Calculate estimated economic and environmental
    impact of residue utilization.

    Parameters:
        quantity_kg (float): Residue quantity.
        utilization (str): Selected utilization method.
        moisture (float): Moisture percentage.

    Returns:
        dict: Impact calculation result.
    """

    quantity_kg = float(quantity_kg)
    moisture = float(moisture)

    utilization = str(utilization).strip()


    # ==========================================
    # ESTIMATED GROSS VALUE PER KG (INR)
    # ==========================================

    value_rates = {
        "Pellet Production": 18.0,
        "Briquette Production": 14.0,
        "Biochar": 25.0,
        "Biochar Production": 25.0,
        "Biomass Fuel": 12.0,
        "Biomass Energy": 12.0,
        "Animal Feed": 8.0,
        "Composting": 6.0,
        "Animal Bedding": 5.0,
        "Mulching": 4.0,
    }

    rate = value_rates.get(
        utilization,
        6.0
    )

    # ==========================================
    # ESTIMATED OPERATIONAL COST PER KG (INR)
    # ==========================================

    cost_rates = {
        "Pellet Production": 6.5,
        "Briquette Production": 5.0,
        "Biochar": 7.5,
        "Biochar Production": 7.5,
        "Biomass Fuel": 3.0,
        "Biomass Energy": 3.0,
        "Animal Feed": 2.5,
        "Composting": 2.0,
        "Animal Bedding": 1.5,
        "Mulching": 1.2,
    }

    cost_rate = cost_rates.get(
        utilization,
        2.5
    )

    # ==========================================
    # MOISTURE ADJUSTMENT FACTOR
    # ==========================================

    if moisture > 50:
        moisture_factor = 0.70

    elif moisture > 30:
        moisture_factor = 0.85

    else:
        moisture_factor = 1.00

    estimated_value = (
        quantity_kg
        * rate
        * moisture_factor
    )

    estimated_cost = (
        quantity_kg
        * cost_rate
    )

    net_profit = max(
        0.0,
        estimated_value - estimated_cost
    )

    # ==========================================
    # CO2 REDUCTION ESTIMATION (kg CO2e per kg)
    # ==========================================

    co2_rates = {
        "Biochar": 1.30,
        "Biochar Production": 1.30,
        "Pellet Production": 0.95,
        "Briquette Production": 0.90,
        "Biomass Fuel": 0.85,
        "Biomass Energy": 0.85,
        "Composting": 0.45,
        "Mulching": 0.40,
        "Animal Feed": 0.35,
        "Animal Bedding": 0.30,
    }

    co2_rate = co2_rates.get(
        utilization,
        0.45
    )

    co2_reduction = (
        quantity_kg * co2_rate
    )

    # Average mature tree absorbs ~21.77 kg CO2 / year
    trees_equivalent = round(
        co2_reduction / 21.77,
        1
    )

    # ==========================================
    # RESULT
    # ==========================================

    return {
        "estimated_value": round(
            estimated_value,
            2
        ),

        "estimated_cost": round(
            estimated_cost,
            2
        ),

        "net_profit": round(
            net_profit,
            2
        ),

        "rate_per_kg": rate,

        "co2_reduction": round(
            co2_reduction,
            2
        ),

        "trees_equivalent": trees_equivalent,

        "utilization": utilization
    }