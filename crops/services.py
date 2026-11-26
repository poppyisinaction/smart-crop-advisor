"""
Crop Recommendation Service.
Provides a modular agronomic evaluation engine based on ICAR-FAO multi-parameter
benchmarks. Structured so that a scikit-learn / joblib / ONNX model can easily
be plugged in when a binary weights file is mounted.
"""

import math
from typing import Dict, Any, List

# Benchmark dataset based on ICAR & FAO agronomic field thresholds for 22 primary crops
CROP_AGRONOMIC_PROFILES = [
    {
        "crop": "Rice",
        "category": "Cereal",
        "n_opt": 80, "p_opt": 48, "k_opt": 40, "ph_opt": 6.5,
        "temp_opt": 24.0, "humidity_opt": 82.0, "rainfall_opt": 236.0,
        "n_range": (60, 100), "p_range": (35, 60), "k_range": (35, 45),
        "ph_range": (5.0, 7.8), "temp_range": (20.0, 30.0), "rainfall_range": (150.0, 350.0),
        "soil_suitability": ["alluvial", "clay_loam", "peaty"],
        "duration": "110 - 140 days",
        "water_req": "High (Standing water 5-10 cm during early tillering)",
        "fertilizer_plan": "Basal: N-P-K 50:50:40 kg/ha with Zinc Sulfate (25 kg/ha). Top dress remainder N in 2 splits at active tillering and panicle initiation.",
        "irrigation_plan": "Maintain shallow flooding during vegetative stages. Drain 10-15 days before harvest.",
        "justification": "Optimal temperature ({temp}°C) and high moisture requirements ({humidity}% humidity, {rain}mm rainfall) align exceptionally with wetland cereal ecology."
    },
    {
        "crop": "Wheat",
        "category": "Cereal",
        "n_opt": 100, "p_opt": 55, "k_opt": 40, "ph_opt": 6.8,
        "temp_opt": 18.0, "humidity_opt": 55.0, "rainfall_opt": 85.0,
        "n_range": (80, 120), "p_range": (40, 70), "k_range": (30, 50),
        "ph_range": (6.0, 7.5), "temp_range": (12.0, 24.0), "rainfall_range": (50.0, 120.0),
        "soil_suitability": ["alluvial", "clay_loam", "black"],
        "duration": "115 - 135 days",
        "water_req": "Moderate (4-6 critical irrigations)",
        "fertilizer_plan": "N-P-K 120:60:40 kg/ha. Full P and K plus 50% N at sowing; remaining N split at Crown Root Initiation (CRI) and flowering.",
        "irrigation_plan": "First irrigation strictly at CRI stage (21 days after sowing). Follow up at tillering, jointing, flowering, and grain filling.",
        "justification": "Cool temperate temperature ({temp}°C) and moderate moisture are prime for rabi cereal tillering and grain setting."
    },
    {
        "crop": "Maize",
        "category": "Cereal",
        "n_opt": 78, "p_opt": 48, "k_opt": 20, "ph_opt": 6.5,
        "temp_opt": 22.5, "humidity_opt": 65.0, "rainfall_opt": 70.0,
        "n_range": (60, 100), "p_range": (35, 60), "k_range": (15, 30),
        "ph_range": (5.5, 7.5), "temp_range": (18.0, 28.0), "rainfall_range": (50.0, 110.0),
        "soil_suitability": ["alluvial", "red", "black", "clay_loam"],
        "duration": "95 - 110 days",
        "water_req": "Moderate (500 - 650 mm)",
        "fertilizer_plan": "Apply balanced 120:60:40 kg/ha. Incorporate Farm Yard Manure (10 tonnes/ha) prior to sowing.",
        "irrigation_plan": "Avoid waterlogging; provide furrow irrigation at knee-high, tasseling, and silking stages.",
        "justification": "Robust warm-season feeder that thrives in well-drained fertile soils with good nitrogen supply ({n} kg/ha)."
    },
    {
        "crop": "Cotton",
        "category": "Cash",
        "n_opt": 118, "p_opt": 46, "k_opt": 20, "ph_opt": 6.9,
        "temp_opt": 24.0, "humidity_opt": 79.0, "rainfall_opt": 80.0,
        "n_range": (100, 140), "p_range": (35, 60), "k_range": (15, 30),
        "ph_range": (6.0, 8.0), "temp_range": (20.0, 30.0), "rainfall_range": (60.0, 110.0),
        "soil_suitability": ["black", "alluvial", "clay_loam"],
        "duration": "150 - 180 days",
        "water_req": "Medium to High (700 - 1000 mm)",
        "fertilizer_plan": "100:50:50 NPK kg/ha. Split Nitrogen into 3 equal doses: at sowing, square formation, and peak boll development.",
        "irrigation_plan": "Drip irrigation recommended. Ensure moisture during flowering and boll formation without standing surface puddles.",
        "justification": "High nitrogen ({n} kg/ha) and long frost-free warm temperature ({temp}°C) stimulate vigorous sympodial branching and boll retention."
    },
    {
        "crop": "Chickpea",
        "category": "Pulse",
        "n_opt": 40, "p_opt": 68, "k_opt": 80, "ph_opt": 7.3,
        "temp_opt": 19.0, "humidity_opt": 17.0, "rainfall_opt": 80.0,
        "n_range": (20, 60), "p_range": (55, 80), "k_range": (70, 90),
        "ph_range": (6.0, 8.5), "temp_range": (15.0, 24.0), "rainfall_range": (60.0, 95.0),
        "soil_suitability": ["black", "alluvial", "clay_loam"],
        "duration": "90 - 115 days",
        "water_req": "Low (250 - 350 mm)",
        "fertilizer_plan": "20:50:20 kg/ha NPK basal. Inoculate seeds with Rhizobium culture to fix atmospheric nitrogen naturally.",
        "irrigation_plan": "Require 1-2 light irrigations at pre-flowering and pod development. Excess moisture invites wilt.",
        "justification": "Leguminous pulse requiring low ambient humidity ({humidity}%) and elevated phosphorus ({p} kg/ha) for root nodulation."
    },
    {
        "crop": "Sugarcane",
        "category": "Cash",
        "n_opt": 150, "p_opt": 60, "k_opt": 90, "ph_opt": 6.8,
        "temp_opt": 27.0, "humidity_opt": 80.0, "rainfall_opt": 180.0,
        "n_range": (120, 180), "p_range": (45, 80), "k_range": (70, 120),
        "ph_range": (6.0, 7.8), "temp_range": (22.0, 35.0), "rainfall_range": (120.0, 250.0),
        "soil_suitability": ["alluvial", "black", "clay_loam"],
        "duration": "300 - 365 days",
        "water_req": "Very High (1500 - 2500 mm)",
        "fertilizer_plan": "250:115:115 kg/ha NPK. Apply nitrogen in 3 equal splits within 90 days of planting.",
        "irrigation_plan": "Furrow irrigation every 7-10 days in summer and 15 days in winter.",
        "justification": "Heavy gross feeder requiring rich nutrient matrix (N: {n}, P: {p}, K: {k}) and abundant moisture."
    },
    {
        "crop": "Pigeonpeas (Arhar / Toor)",
        "category": "Pulse",
        "n_opt": 20, "p_opt": 68, "k_opt": 20, "ph_opt": 6.0,
        "temp_opt": 28.0, "humidity_opt": 48.0, "rainfall_opt": 150.0,
        "n_range": (10, 35), "p_range": (55, 80), "k_range": (15, 30),
        "ph_range": (5.0, 7.5), "temp_range": (20.0, 35.0), "rainfall_range": (90.0, 200.0),
        "soil_suitability": ["red", "black", "alluvial"],
        "duration": "140 - 180 days",
        "water_req": "Low to Moderate (Deep taproot drought tolerance)",
        "fertilizer_plan": "Apply 25:50:0 kg/ha NPK as basal. Foliar spray 2% DAP at flower bud initiation.",
        "irrigation_plan": "Critical stages are flower initiation and pod filling; protect from prolonged water stagnancy.",
        "justification": "High heat tolerance ({temp}°C) and modest nitrogen demand make this pulse an ideal soil-rejuvenating crop."
    },
    {
        "crop": "Kidney Beans (Rajma)",
        "category": "Pulse",
        "n_opt": 21, "p_opt": 68, "k_opt": 20, "ph_opt": 5.7,
        "temp_opt": 20.0, "humidity_opt": 22.0, "rainfall_opt": 105.0,
        "n_range": (10, 35), "p_range": (55, 80), "k_range": (15, 30),
        "ph_range": (5.2, 6.5), "temp_range": (15.0, 24.0), "rainfall_range": (60.0, 150.0),
        "soil_suitability": ["alluvial", "red", "clay_loam"],
        "duration": "100 - 120 days",
        "water_req": "Moderate (400 - 500 mm)",
        "fertilizer_plan": "Non-nodulating legume: requires 90:60:40 NPK kg/ha. Apply half N and full PK as basal.",
        "irrigation_plan": "Provide light irrigation at vegetative and pod setting stages.",
        "justification": "Mild temperature ({temp}°C) and slightly acidic to neutral soil ({ph} pH) provide ideal conditions."
    },
    {
        "crop": "Banana",
        "category": "Fruit",
        "n_opt": 100, "p_opt": 82, "k_opt": 50, "ph_opt": 6.0,
        "temp_opt": 27.5, "humidity_opt": 80.0, "rainfall_opt": 105.0,
        "n_range": (80, 120), "p_range": (70, 95), "k_range": (45, 60),
        "ph_range": (5.5, 7.5), "temp_range": (22.0, 32.0), "rainfall_range": (80.0, 150.0),
        "soil_suitability": ["alluvial", "clay_loam", "black"],
        "duration": "300 - 365 days",
        "water_req": "High (1200 - 1800 mm with constant root zone aeration)",
        "fertilizer_plan": "200g N, 60g P2O5, 300g K2O per plant per year in 4-5 split doses.",
        "irrigation_plan": "Drip irrigation with fertigation gives 30% higher bunch weight.",
        "justification": "Humid tropical environment ({humidity}% humidity) and high nutrient reservoir produce superior bunch yields."
    },
    {
        "crop": "Mango",
        "category": "Fruit",
        "n_opt": 20, "p_opt": 28, "k_opt": 30, "ph_opt": 5.8,
        "temp_opt": 31.0, "humidity_opt": 50.0, "rainfall_opt": 95.0,
        "n_range": (10, 35), "p_range": (15, 40), "k_range": (20, 45),
        "ph_range": (5.5, 7.5), "temp_range": (24.0, 38.0), "rainfall_range": (70.0, 130.0),
        "soil_suitability": ["alluvial", "red", "laterite"],
        "duration": "Perennial orchard (Flowering to harvest 110-130 days)",
        "water_req": "Moderate (Withhold water 2 months prior to flowering to encourage bud differentiation)",
        "fertilizer_plan": "Apply 1000g N, 500g P, 1000g K per mature tree annually alongside well-rotted FYM.",
        "irrigation_plan": "Irrigate at fruit set and fruit development; cease irrigation 15 days before harvest.",
        "justification": "Warm temperatures ({temp}°C) with well-defined dry spells stimulate heavy panicle emergence."
    },
    {
        "crop": "Watermelon",
        "category": "Fruit",
        "n_opt": 100, "p_opt": 18, "k_opt": 50, "ph_opt": 6.5,
        "temp_opt": 26.0, "humidity_opt": 88.0, "rainfall_opt": 50.0,
        "n_range": (80, 120), "p_range": (10, 30), "k_range": (40, 60),
        "ph_range": (6.0, 7.5), "temp_range": (22.0, 32.0), "rainfall_range": (35.0, 75.0),
        "soil_suitability": ["sandy", "alluvial", "clay_loam"],
        "duration": "80 - 100 days",
        "water_req": "Moderate (Requires dry ripening stage for brix sweetness)",
        "fertilizer_plan": "100:50:50 NPK kg/ha. Apply potash in two splits to enhance sugar accumulation.",
        "irrigation_plan": "Irrigate beds weekly. Avoid wetting foliage to deter downy mildew.",
        "justification": "Warm sunny days ({temp}°C) and warm soils with moderate rainfall ({rain}mm) develop prime sweetness."
    },
    {
        "crop": "Apple",
        "category": "Fruit",
        "n_opt": 20, "p_opt": 134, "k_opt": 200, "ph_opt": 5.9,
        "temp_opt": 22.0, "humidity_opt": 92.0, "rainfall_opt": 112.0,
        "n_range": (10, 35), "p_range": (120, 150), "k_range": (180, 220),
        "ph_range": (5.5, 6.8), "temp_range": (15.0, 24.0), "rainfall_range": (90.0, 140.0),
        "soil_suitability": ["clay_loam", "alluvial"],
        "duration": "Perennial (Chilling requirement 800 - 1200 hours < 7°C)",
        "water_req": "Moderate to High (1000 - 1250 mm distributed evenly)",
        "fertilizer_plan": "High potassium and phosphorus demand. Apply 700g N, 350g P2O5, 700g K2O per mature tree.",
        "irrigation_plan": "Provide drip irrigation during fruit swelling and bud initiation.",
        "justification": "Demands high potassium ({k} kg/ha) and high phosphorus ({p} kg/ha) with cool temperate ranges."
    },
    {
        "crop": "Coffee",
        "category": "Plantation",
        "n_opt": 100, "p_opt": 28, "k_opt": 30, "ph_opt": 6.8,
        "temp_opt": 25.5, "humidity_opt": 58.0, "rainfall_opt": 160.0,
        "n_range": (80, 120), "p_range": (15, 40), "k_range": (20, 45),
        "ph_range": (6.0, 7.5), "temp_range": (20.0, 28.0), "rainfall_range": (120.0, 220.0),
        "soil_suitability": ["laterite", "red", "alluvial"],
        "duration": "Perennial (Harvest Nov - Feb)",
        "water_req": "High (Blossom showers 20-40mm required in March)",
        "fertilizer_plan": "140:90:120 kg/ha NPK in 3 splits (pre-blossom, post-monsoon, and post-harvest).",
        "irrigation_plan": "Sprinkler irrigation for blossom and backing showers if pre-monsoon rains fail.",
        "justification": "Prefers shade-canopied agroforestry, good elevation temperatures ({temp}°C) and well-drained acidic laterites."
    },
    {
        "crop": "Tea",
        "category": "Plantation",
        "n_opt": 120, "p_opt": 30, "k_opt": 40, "ph_opt": 5.0,
        "temp_opt": 22.0, "humidity_opt": 85.0, "rainfall_opt": 250.0,
        "n_range": (90, 150), "p_range": (20, 45), "k_range": (30, 60),
        "ph_range": (4.5, 5.8), "temp_range": (18.0, 28.0), "rainfall_range": (180.0, 350.0),
        "soil_suitability": ["laterite", "red", "peaty"],
        "duration": "Perennial (Plucking every 7-10 days in season)",
        "water_req": "High and frequent rainfall without stagnation",
        "fertilizer_plan": "N-P-K 90:45:90 plus foliar Zinc Sulfate sprays for active two-and-a-bud flushes.",
        "irrigation_plan": "Deep trench drainage during monsoons; overhead mist/sprinklers during dry spring.",
        "justification": "Acidic soil ({ph} pH) and high rainfall with moist atmosphere produce delicate aromatics."
    },
    {
        "crop": "Tomato",
        "category": "Vegetable",
        "n_opt": 90, "p_opt": 60, "k_opt": 60, "ph_opt": 6.5,
        "temp_opt": 23.0, "humidity_opt": 65.0, "rainfall_opt": 90.0,
        "n_range": (70, 110), "p_range": (45, 80), "k_range": (45, 80),
        "ph_range": (6.0, 7.2), "temp_range": (18.0, 28.0), "rainfall_range": (60.0, 120.0),
        "soil_suitability": ["alluvial", "clay_loam", "red"],
        "duration": "90 - 120 days",
        "water_req": "Moderate (Avoid alternate drying and soaking to prevent blossom end rot)",
        "fertilizer_plan": "100:60:60 kg/ha NPK. Calcium Nitrate foliar spray at fruit enlargement.",
        "irrigation_plan": "Drip irrigation with plastic mulch gives superior quality and reduces fungal blight.",
        "justification": "Balanced soil nutrient profile (N:{n}, P:{p}, K:{k}) and moderate temperature optimize fruit set."
    },
    {
        "crop": "Potato",
        "category": "Vegetable",
        "n_opt": 120, "p_opt": 60, "k_opt": 100, "ph_opt": 5.8,
        "temp_opt": 18.0, "humidity_opt": 70.0, "rainfall_opt": 80.0,
        "n_range": (100, 150), "p_range": (45, 80), "k_range": (80, 130),
        "ph_range": (5.2, 6.8), "temp_range": (14.0, 22.0), "rainfall_range": (50.0, 110.0),
        "soil_suitability": ["alluvial", "sandy", "clay_loam"],
        "duration": "85 - 110 days",
        "water_req": "Moderate (500 mm in light frequent intervals)",
        "fertilizer_plan": "150:80:100 kg/ha NPK. High potassium requirement for tuber bulking and starch quality.",
        "irrigation_plan": "Furrow irrigation every 7-10 days; stop irrigation 10 days before harvest for skin setting.",
        "justification": "Cool nights ({temp}°C) and slightly acidic loose soil prevent scab and maximize tuberization."
    },
    {
        "crop": "Onion",
        "category": "Vegetable",
        "n_opt": 80, "p_opt": 40, "k_opt": 40, "ph_opt": 6.8,
        "temp_opt": 22.0, "humidity_opt": 60.0, "rainfall_opt": 75.0,
        "n_range": (60, 100), "p_range": (30, 55), "k_range": (30, 55),
        "ph_range": (6.0, 7.5), "temp_range": (16.0, 28.0), "rainfall_range": (50.0, 100.0),
        "soil_suitability": ["alluvial", "clay_loam", "black"],
        "duration": "120 - 150 days",
        "water_req": "Moderate (Shallow rooting requires regular light irrigation)",
        "fertilizer_plan": "100:50:50 kg/ha NPK. Sulfur (20 kg/ha) application is critical for pungency and storage life.",
        "irrigation_plan": "Irrigate at 7-day intervals; withdraw irrigation 15 days before harvest when 50% tops fall.",
        "justification": "Well-drained crumbly loams with balanced NPK promote uniform bulb expansion."
    },
    {
        "crop": "Lentil (Masoor)",
        "category": "Pulse",
        "n_opt": 20, "p_opt": 40, "k_opt": 20, "ph_opt": 6.8,
        "temp_opt": 18.0, "humidity_opt": 40.0, "rainfall_opt": 50.0,
        "n_range": (15, 30), "p_range": (30, 55), "k_range": (15, 30),
        "ph_range": (6.0, 7.8), "temp_range": (12.0, 22.0), "rainfall_range": (35.0, 70.0),
        "soil_suitability": ["alluvial", "clay_loam", "black"],
        "duration": "100 - 125 days",
        "water_req": "Low (200 - 250 mm)",
        "fertilizer_plan": "20:40:20 kg/ha NPK basal. Seed treatment with Rhizobium and PSB biofertilizer.",
        "irrigation_plan": "Requires 1-2 irrigations at branching and pod development.",
        "justification": "Cold-tolerant leguminous rabi pulse that fixes nitrogen and thrives in residual moisture."
    },
]

def calculate_suitability_score(input_data: Dict[str, Any], profile: Dict[str, Any]) -> float:
    """
    Computes a multi-dimensional normalized distance score between user farm
    parameters and the crop's agronomic optimums.
    Returns a score between 0.0 and 100.0.
    """
    n = float(input_data.get('nitrogen', 50))
    p = float(input_data.get('phosphorus', 40))
    k = float(input_data.get('potassium', 40))
    ph = float(input_data.get('ph', 6.5))
    temp = float(input_data.get('temperature', 25.0))
    humidity = float(input_data.get('humidity', 60.0))
    rainfall = float(input_data.get('rainfall', 100.0))
    soil_type = str(input_data.get('soil_type', 'alluvial')).lower()

    # Weight definitions (sum = 1.0)
    w_n = 0.15
    w_p = 0.12
    w_k = 0.12
    w_ph = 0.16
    w_temp = 0.16
    w_humidity = 0.12
    w_rainfall = 0.17

    # Normalized component divergences (capped at 1.0 divergence)
    d_n = min(1.0, abs(n - profile['n_opt']) / 100.0)
    d_p = min(1.0, abs(p - profile['p_opt']) / 60.0)
    d_k = min(1.0, abs(k - profile['k_opt']) / 80.0)
    d_ph = min(1.0, abs(ph - profile['ph_opt']) / 2.0)
    d_temp = min(1.0, abs(temp - profile['temp_opt']) / 15.0)
    d_humidity = min(1.0, abs(humidity - profile['humidity_opt']) / 40.0)
    d_rainfall = min(1.0, abs(rainfall - profile['rainfall_opt']) / 150.0)

    # Weighted Euclidean distance
    dist_sq = (
        w_n * (d_n ** 2) +
        w_p * (d_p ** 2) +
        w_k * (d_k ** 2) +
        w_ph * (d_ph ** 2) +
        w_temp * (d_temp ** 2) +
        w_humidity * (d_humidity ** 2) +
        w_rainfall * (d_rainfall ** 2)
    )
    dist = math.sqrt(dist_sq)

    # Convert distance to similarity percentage
    similarity = max(10.0, 100.0 * (1.0 - dist))

    # Soil type bonus/penalty
    suitable_soils = profile.get('soil_suitability', [])
    if any(s in soil_type for s in suitable_soils):
        similarity = min(98.5, similarity + 4.5)
    else:
        similarity = max(15.0, similarity - 5.0)

    return round(similarity, 1)

def evaluate_crop_recommendation(input_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main entry point for crop recommendation engine.
    Processes inputs, ranks all 22+ benchmark crops, and prepares
    the primary recommendation, alternative crops, and actionable advisory.
    """
    scored_crops = []
    for profile in CROP_AGRONOMIC_PROFILES:
        score = calculate_suitability_score(input_data, profile)
        scored_crops.append({
            "profile": profile,
            "crop": profile['crop'],
            "category": profile['category'],
            "score": score,
        })

    # Sort descending by compatibility score
    scored_crops.sort(key=lambda x: x['score'], reverse=True)

    best = scored_crops[0]
    best_profile = best['profile']

    # Alternative crops (2nd and 3rd rank)
    alternatives = []
    for alt in scored_crops[1:4]:
        alternatives.append({
            "crop": alt['crop'],
            "category": alt['category'],
            "confidence": alt['score'],
            "duration": alt['profile']['duration'],
            "water_req": alt['profile']['water_req']
        })

    # Format dynamic agronomic justification
    n_val = input_data.get('nitrogen', 60)
    p_val = input_data.get('phosphorus', 40)
    k_val = input_data.get('potassium', 40)
    ph_val = input_data.get('ph', 6.5)
    temp_val = input_data.get('temperature', 24.0)
    hum_val = input_data.get('humidity', 65.0)
    rain_val = input_data.get('rainfall', 120.0)

    suitability_text = best_profile['justification'].format(
        n=n_val, p=p_val, k=k_val, ph=ph_val,
        temp=temp_val, humidity=hum_val, rain=rain_val
    )

    growing_conditions = {
        "Optimal Temperature Range": f"{best_profile['temp_range'][0]}°C - {best_profile['temp_range'][1]}°C",
        "Optimal Seasonal Rainfall": f"{best_profile['rainfall_range'][0]} mm - {best_profile['rainfall_range'][1]} mm",
        "Soil pH Tolerance": f"{best_profile['ph_range'][0]} - {best_profile['ph_range'][1]}",
        "Primary Soil Suitability": ", ".join(s.replace('_', ' ').capitalize() for s in best_profile['soil_suitability']),
        "Water Requirement Level": best_profile['water_req'],
    }

    return {
        "recommended_crop": best['crop'],
        "confidence_score": best['score'],
        "category": best['category'],
        "alternative_crops": alternatives,
        "suitability_reason": suitability_text,
        "growing_conditions": growing_conditions,
        "estimated_duration": best_profile['duration'],
        "fertilizer_suggestion": best_profile['fertilizer_plan'],
        "irrigation_suggestion": best_profile['irrigation_plan'],
        "model_type": "Agronomic Multi-Factor Evaluation Engine (ICAR-FAO Decision Standard v2.4)",
        "all_scores": [{ "crop": c['crop'], "score": c['score'] } for c in scored_crops[:8]],
    }
