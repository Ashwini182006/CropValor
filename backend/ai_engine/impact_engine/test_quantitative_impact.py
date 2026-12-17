# ============================================================
# CropValor
# TEST - QUANTITATIVE IMPACT ENGINE + ARII
# ============================================================

from ai_engine.impact_engine.quantitative_impact import calculate_quantitative_impact


# ============================================================
# TEST INPUT
# ============================================================

quantity_kg = 2000

utilization = "Biochar"

moisture = 20

feasibility_score = 82


# ============================================================
# RUN QUANTITATIVE IMPACT ENGINE
# ============================================================

result = calculate_quantitative_impact(

    quantity_kg=quantity_kg,

    utilization=utilization,

    moisture=moisture,

    feasibility_score=feasibility_score
)


# ============================================================
# DISPLAY RESULT
# ============================================================

print("\n")
print("=" * 70)
print("          CropValor")
print("     QUANTITATIVE IMPACT ENGINE TEST")
print("=" * 70)


# ============================================================
# INPUT
# ============================================================

print("\nINPUT")
print("-" * 70)

print(f"Residue Quantity       : {quantity_kg} kg")
print(f"Utilization Pathway    : {utilization}")
print(f"Moisture               : {moisture}%")
print(f"Feasibility Score      : {feasibility_score}/100")


# ============================================================
# EXISTING IMPACT ENGINE
# ============================================================

base = result["base_impact"]

print("\n")
print("EXISTING IMPACT ENGINE")
print("-" * 70)

print(
    f"Estimated Value        : ₹{base['estimated_value']:,.2f}"
)

print(
    f"Estimated Cost         : ₹{base['estimated_cost']:,.2f}"
)

print(
    f"Net Profit             : ₹{base['net_profit']:,.2f}"
)

print(
    f"Rate per Kg            : ₹{base['rate_per_kg']:,.2f}"
)

print(
    f"CO2 Reduction          : {base['co2_reduction']:,.2f} kg CO2e"
)

print(
    f"Tree Equivalent        : {base['trees_equivalent']}"
)


# ============================================================
# QUANTITATIVE METRICS
# ============================================================

metrics = result["quantitative_metrics"]

print("\n")
print("QUANTITATIVE IMPACT")
print("-" * 70)

print(
    f"Useful Output          : "
    f"{metrics['useful_output_kg']:,.2f} kg"
)

print(
    f"Utilization Efficiency : "
    f"{metrics['utilization_efficiency']:.2f}%"
)


# ============================================================
# ARII BREAKDOWN
# ============================================================

arii_data = result["arii_breakdown"]

print("\n")
print("ARII BREAKDOWN")
print("-" * 70)

print(
    f"Economic Value         : "
    f"{arii_data['economic_value']:.2f}/100"
)

print(
    f"Resource Feasibility   : "
    f"{arii_data['resource_feasibility']:.2f}/100"
)

print(
    f"Utilization Efficiency : "
    f"{arii_data['utilization_efficiency']:.2f}/100"
)

print(
    f"Environmental Benefit  : "
    f"{arii_data['environmental_benefit']:.2f}/100"
)


# ============================================================
# FINAL ARII
# ============================================================

print("\n")
print("=" * 70)
print("FINAL ARII")
print("=" * 70)

print(f"\nARII = "f"{result['arii']:.2f} / 100")

print(f"{result['arii_category']}")

print("\n")
print("=" * 70)
print("TEST COMPLETED")
print("=" * 70)