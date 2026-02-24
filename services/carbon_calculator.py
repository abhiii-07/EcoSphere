import joblib
import numpy as np

reg_model = joblib.load("ml/carbon_model.pkl")
kmeans_model = joblib.load("ml/kmeans_model.pkl")

def analyze_carbon(data):

    # -------------------------
    # Linear Regression Features
    # -------------------------

    reg_features = np.array([[
        data.distance_km,
        data.transport_factor,
        data.electricity_kwh,
        data.shopping_amount,
        data.shopping_factor
    ]])

    predicted_emission = reg_model.predict(reg_features)[0]

    # -------------------------
    # Impact Level Classification
    # -------------------------

    if predicted_emission < 150:
        impact_level = "Low Emission"
    elif predicted_emission < 300:
        impact_level = "Moderate Emission"
    else:
        impact_level = "High Emission"

    # -------------------------
    # Eco Grade System
    # -------------------------

    if predicted_emission < 100:
        eco_grade = "A"
    elif predicted_emission < 200:
        eco_grade = "B"
    elif predicted_emission < 350:
        eco_grade = "C"
    else:
        eco_grade = "D"

    # -------------------------
    # Emission Breakdown
    # -------------------------

    transport_emission   = data.distance_km * data.transport_factor
    electricity_emission = data.electricity_kwh * 0.5
    # Normalize shopping: ₹ spend divided by 1000 to scale proportionally
    shopping_emission    = (data.shopping_amount / 1000) * data.shopping_factor

    # -------------------------
    # Dominant Source (correct dict-based comparison)
    # -------------------------

    emissions = {
        "Transport":   transport_emission,
        "Electricity": electricity_emission,
        "Shopping":    shopping_emission,
    }
    dominant_source = max(emissions, key=emissions.get)

    # -------------------------
    # Smart Suggestion Engine
    # -------------------------

    suggestion_map = {
        "Transport": [
            "Consider using public transport or EV vehicles.",
            "Try carpooling or reducing unnecessary travel."
        ],
        "Electricity": [
            "Switch to energy-efficient appliances.",
            "Consider solar panels or renewable energy sources."
        ],
        "Shopping": [
            "Choose eco-friendly or sustainable brands.",
            "Reduce impulse buying and prefer reusable products."
        ]
    }
    suggestions = suggestion_map[dominant_source]

    # -------------------------
    # KMeans Clustering
    # -------------------------

    cluster_features = np.array([[
        transport_emission,
        electricity_emission,
        shopping_emission
    ]])

    cluster = kmeans_model.predict(cluster_features)[0]

    cluster_labels = {
        0: "Low Impact User",
        1: "Medium Impact User",
        2: "High Impact User"
    }

    # -------------------------
    # Reward Logic
    # -------------------------

    baseline     = 400
    carbon_saved = max(0, baseline - predicted_emission)
    green_points = carbon_saved * 100

    return {
        "predicted_emission":       round(float(predicted_emission), 2),
        "cluster_group":            cluster_labels.get(int(cluster), "Unknown"),
        "impact_level":             impact_level,
        "dominant_emission_source": dominant_source,
        "carbon_saved":             round(float(carbon_saved), 2),
        "green_points":             int(green_points),
        "eco_grade":                eco_grade,
        "suggestions":              suggestions,
        "emission_breakdown": {
            "transport":   round(float(transport_emission), 2),
            "electricity": round(float(electricity_emission), 2),
            "shopping":    round(float(shopping_emission), 2)
        }
    }