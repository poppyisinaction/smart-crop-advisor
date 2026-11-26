"""
Soil Health Diagnostics Service.
Implements agronomic evaluation standards for soil fertility indices,
organic carbon adequacy, pH buffering capacity, and targeted amendments.
"""

from typing import Dict, Any

def analyze_soil_metrics(data: Dict[str, Any]) -> Dict[str, Any]:
    n = float(data.get('nitrogen', 0))
    p = float(data.get('phosphorus', 0))
    k = float(data.get('potassium', 0))
    ph = float(data.get('ph', 7.0))
    soc = float(data.get('organic_carbon', 0.6))
    soil_type = str(data.get('soil_type', 'alluvial'))

    # 1. Nitrogen Status (Standard Agricultural Benchmark kg/ha)
    if n < 140:
        n_status = "Deficient"
        n_score = 35
    elif n < 280:
        n_status = "Sub-optimal"
        n_score = 65
    elif n <= 450:
        n_status = "Optimal"
        n_score = 95
    else:
        n_status = "High / Excess"
        n_score = 75

    # 2. Phosphorus Status (Olsen P method kg/ha)
    if p < 15:
        p_status = "Deficient"
        p_score = 35
    elif p < 25:
        p_status = "Sub-optimal"
        p_score = 68
    elif p <= 55:
        p_status = "Optimal"
        p_score = 98
    else:
        p_status = "High / Luxuriant"
        p_score = 78

    # 3. Potassium Status (Available K2O kg/ha)
    if k < 120:
        k_status = "Deficient"
        k_score = 35
    elif k < 180:
        k_status = "Sub-optimal"
        k_score = 70
    elif k <= 320:
        k_status = "Optimal"
        k_score = 98
    else:
        k_status = "High / Luxuriant"
        k_score = 80

    # 4. Soil pH Reaction Status
    if ph < 5.2:
        ph_status = "Strongly Acidic (Aluminium Toxicity Risk)"
        ph_score = 40
    elif ph < 6.2:
        ph_status = "Moderately Acidic"
        ph_score = 75
    elif ph <= 7.5:
        ph_status = "Neutral / Ideal Microbial Activity"
        ph_score = 100
    elif ph <= 8.5:
        ph_status = "Moderately Alkaline (Calcareous)"
        ph_score = 70
    else:
        ph_status = "Strongly Alkaline / Sodic"
        ph_score = 42

    # 5. Soil Organic Carbon (SOC %)
    if soc < 0.5:
        soc_status = "Low (< 0.5%)"
        soc_score = 40
    elif soc <= 0.75:
        soc_status = "Moderate (0.5 - 0.75%)"
        soc_score = 75
    else:
        soc_status = "High / Healthy (> 0.75%)"
        soc_score = 98

    # Calculate Weighted Composite Score (0 - 100)
    composite = (
        (n_score * 0.22) +
        (p_score * 0.20) +
        (k_score * 0.20) +
        (ph_score * 0.20) +
        (soc_score * 0.18)
    )
    health_score = int(round(composite))

    if health_score >= 85:
        grade = "Excellent (Grade A)"
        badge_class = "success"
    elif health_score >= 70:
        grade = "Good / Productive (Grade B)"
        badge_class = "primary"
    elif health_score >= 55:
        grade = "Moderate / Needs Amendment (Grade C)"
        badge_class = "warning"
    else:
        grade = "Poor / Nutrient Impoverished (Grade D)"
        badge_class = "danger"

    # Actionable Corrective Recommendations
    recs = []

    # pH specific
    if ph < 6.2:
        recs.append({
            "category": "pH Correction (Liming)",
            "action": f"Apply Agricultural Limestone (CaCO3) or Dolomite at 2.0 - 3.5 tonnes/ha to neutralize soil acidity and unlock fixed phosphorus.",
            "urgency": "High" if ph < 5.5 else "Medium"
        })
    elif ph > 7.8:
        recs.append({
            "category": "pH Correction (Alkalinity / Sodicity)",
            "action": f"Incorporate Agricultural Gypsum (Calcium Sulfate) at 1.5 - 2.5 tonnes/ha followed by leaching to displace sodium ions.",
            "urgency": "High" if ph > 8.5 else "Medium"
        })

    # Organic matter
    if soc < 0.75:
        recs.append({
            "category": "Organic Carbon Enrichment",
            "action": "Incorporate well-cured Farm Yard Manure (FYM) or Vermicompost @ 5-8 tonnes/ha before seasonal ploughing. Practice green manuring with Sesbania (Dhaincha) or Sunn hemp.",
            "urgency": "High" if soc < 0.5 else "Medium"
        })

    # Nitrogen specific
    if n < 280:
        recs.append({
            "category": "Nitrogen Management",
            "action": "Inoculate seeds with bio-fertilizers (Azotobacter for cereals, Rhizobium for legumes) and apply 25% extra basal nitrogen via neem-coated urea or compost.",
            "urgency": "Medium"
        })
    elif n > 450:
        recs.append({
            "category": "Nitrogen Reduction",
            "action": "Avoid immediate synthetic nitrogen application; excess nitrogen induces vegetative overgrowth, crop lodging, and succulence to insect attacks.",
            "urgency": "Low"
        })

    # Phosphorus specific
    if p < 25:
        recs.append({
            "category": "Phosphorus Unlocking",
            "action": "Apply Phosphate Solubilizing Bacteria (PSB) bio-inoculant @ 2 kg/acre alongside Single Super Phosphate (SSP) placed close to the root zone.",
            "urgency": "High" if p < 15 else "Medium"
        })

    # Potassium specific
    if k < 180:
        recs.append({
            "category": "Potassium Supplementation",
            "action": "Apply Muriate of Potash (MOP) or Sulfate of Potash (SOP) to boost crop stem strength, drought resistance, and grain weight.",
            "urgency": "Medium"
        })

    if not recs:
        recs.append({
            "category": "Maintenance",
            "action": "Soil parameters are well balanced. Maintain current crop rotation and organic mulch practices to sustain soil biology.",
            "urgency": "Low"
        })

    # Chart.js normalized data comparison (scale 0 - 100)
    chart_data = {
        "labels": ["Nitrogen (N)", "Phosphorus (P)", "Potassium (K)", "Soil pH Balance", "Organic Carbon"],
        "actual": [
            min(100, round((n / 350.0) * 100)),
            min(100, round((p / 45.0) * 100)),
            min(100, round((k / 250.0) * 100)),
            min(100, round((1.0 - abs(ph - 6.8) / 3.0) * 100)),
            min(100, round((soc / 1.0) * 100))
        ],
        "benchmark": [100, 100, 100, 100, 100]
    }

    return {
        "health_score": health_score,
        "health_grade": grade,
        "badge_class": badge_class,
        "nitrogen_status": n_status,
        "phosphorus_status": p_status,
        "potassium_status": k_status,
        "ph_status": ph_status,
        "organic_matter_status": soc_status,
        "recommendations": recs,
        "chart_data": chart_data,
    }
