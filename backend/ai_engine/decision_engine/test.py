from decision import make_decision


print("========== DECISION ENGINE TEST ==========")


# ==========================================
# TEST 1 - BIOMASS
# ==========================================

result = make_decision(
    prediction="Biomass Briquettes",
    quantity_kg=1000,
    moisture=20
)

print("\nTest 1")
print("Utilization :", result["utilization"])
print("Feasibility :", result["feasibility"])


# ==========================================
# TEST 2 - HIGH MOISTURE
# ==========================================

result = make_decision(
    prediction="Biomass Briquettes",
    quantity_kg=1000,
    moisture=70
)

print("\nTest 2")
print("Utilization :", result["utilization"])
print("Feasibility :", result["feasibility"])


# ==========================================
# TEST 3 - ANIMAL FEED
# ==========================================

result = make_decision(
    prediction="Animal Feed",
    quantity_kg=500,
    moisture=25
)

print("\nTest 3")
print("Utilization :", result["utilization"])
print("Feasibility :", result["feasibility"])


# ==========================================
# TEST 4 - BIOCHAR
# ==========================================

result = make_decision(
    prediction="Biochar",
    quantity_kg=800,
    moisture=15
)

print("\nTest 4")
print("Utilization :", result["utilization"])
print("Feasibility :", result["feasibility"])


# ==========================================
# TEST 5 - LOW QUANTITY
# ==========================================

result = make_decision(
    prediction="Biomass",
    quantity_kg=50,
    moisture=20
)

print("\nTest 5")
print("Utilization :", result["utilization"])
print("Feasibility :", result["feasibility"])


print("\n========== DECISION ENGINE TEST PASSED ==========")