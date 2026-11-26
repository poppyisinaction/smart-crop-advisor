"""
Fertilizer Recommendation & Nutrient Budgeting Service.
Calculates crop-specific nutrient deficits against standard ICAR/FAO nutrient targets.
Formulates balanced organic and mineral fertilizer schedules.
Includes clear safety precautions.
"""

from typing import Dict, Any

CROP_NUTRIENT_TARGETS = {
    'Rice': {'n': 100, 'p': 50, 'k': 50, 'category': 'Cereal'},
    'Wheat': {'n': 120, 'p': 60, 'k': 40, 'category': 'Cereal'},
    'Maize': {'n': 120, 'p': 60, 'k': 40, 'category': 'Cereal'},
    'Cotton': {'n': 120, 'p': 60, 'k': 60, 'category': 'Cash'},
    'Sugarcane': {'n': 250, 'p': 115, 'k': 115, 'category': 'Cash'},
    'Chickpea': {'n': 20, 'p': 50, 'k': 20, 'category': 'Pulse'},
    'Pigeonpea': {'n': 25, 'p': 50, 'k': 20, 'category': 'Pulse'},
    'Soybean': {'n': 30, 'p': 60, 'k': 40, 'category': 'Oilseed / Legume'},
    'Groundnut': {'n': 25, 'p': 50, 'k': 75, 'category': 'Oilseed'},
    'Mustard': {'n': 80, 'p': 40, 'k': 40, 'category': 'Oilseed'},
    'Tomato': {'n': 120, 'p': 80, 'k': 80, 'category': 'Vegetable'},
    'Potato': {'n': 150, 'p': 80, 'k': 120, 'category': 'Vegetable'},
    'Onion': {'n': 100, 'p': 50, 'k': 60, 'category': 'Vegetable'},
    'Banana': {'n': 200, 'p': 60, 'k': 300, 'category': 'Fruit'},
    'Mango': {'n': 100, 'p': 50, 'k': 100, 'category': 'Fruit'},
}

def calculate_fertilizer_recommendation(data: Dict[str, Any]) -> Dict[str, Any]:
    crop = data.get('crop_name', 'Wheat')
    n_soil = float(data.get('nitrogen', 60))
    p_soil = float(data.get('phosphorus', 30))
    k_soil = float(data.get('potassium', 40))
    soil_type = data.get('soil_type', 'alluvial')
    stage = data.get('crop_stage', 'basal')

    targets = CROP_NUTRIENT_TARGETS.get(crop, {'n': 100, 'p': 50, 'k': 50, 'category': 'General Crop'})
    t_n, t_p, t_k = targets['n'], targets['p'], targets['k']

    # Gaps (in kg/ha of nutrient)
    gap_n = max(0.0, round(t_n - (n_soil * 0.45), 1))
    gap_p = max(0.0, round(t_p - (p_soil * 0.50), 1))
    gap_k = max(0.0, round(t_k - (k_soil * 0.40), 1))

    # Calculate commercial fertilizer quantities (kg/ha)
    # DAP provides 18% N and 46% P2O5
    # Urea provides 46% N
    # MOP provides 60% K2O
    dap_needed = round((gap_p / 0.46), 1) if gap_p > 0 else 0.0
    n_from_dap = dap_needed * 0.18
    remaining_n = max(0.0, gap_n - n_from_dap)
    urea_needed = round((remaining_n / 0.46), 1)
    mop_needed = round((gap_k / 0.60), 1) if gap_k > 0 else 0.0

    # Summary descriptions
    deficiency_summary = {
        'Nitrogen (N)': {'gap': gap_n, 'status': 'Deficient' if gap_n > 20 else 'Adequate'},
        'Phosphorus (P)': {'gap': gap_p, 'status': 'Deficient' if gap_p > 15 else 'Adequate'},
        'Potassium (K)': {'gap': gap_k, 'status': 'Deficient' if gap_k > 15 else 'Adequate'},
    }

    primary_combo = f"Neem-Coated Urea ({urea_needed} kg/ha) + DAP ({dap_needed} kg/ha) + MOP ({mop_needed} kg/ha)"

    # Agronomic reasoning
    reasons = []
    if gap_n > 0:
        reasons.append(f"Nitrogen deficit of {gap_n} kg/ha must be supplemented to sustain active tillering and chlorophyll synthesis.")
    if gap_p > 0:
        reasons.append(f"Phosphorus deficit of {gap_p} kg/ha is critical; applying DAP or SSP stimulates root establishment and early vigor.")
    if gap_k > 0:
        reasons.append(f"Potassium deficit of {gap_k} kg/ha will affect stalk strength and crop drought tolerance; MOP provides fast bioavailable K.")
    if not reasons:
        reasons.append(f"Soil currently satisfies standard nutritional benchmarks for {crop}. Only maintenance organic doses required.")

    reason_text = " ".join(reasons)

    # Split Application Schedule
    schedule = [
        {
            'stage': 'Basal Application (At Final Sowing / Transplanting)',
            'plan': f"Apply 100% of DAP ({dap_needed} kg/ha), 100% of MOP ({mop_needed} kg/ha), and 35% of Urea ({round(urea_needed * 0.35, 1)} kg/ha) placed 5 cm below seed depth."
        },
        {
            'stage': '1st Top Dressing (Active Vegetative / Tillering Stage - 25-30 DAS)',
            'plan': f"Broadcast 35% of Urea ({round(urea_needed * 0.35, 1)} kg/ha) following weeding and irrigation."
        },
        {
            'stage': '2nd Top Dressing (Pre-Flowering / Panicle Initiation Stage - 50-60 DAS)',
            'plan': f"Broadcast the final 30% of Urea ({round(urea_needed * 0.30, 1)} kg/ha) when soil is damp. Optional: 1% 19:19:19 foliar spray."
        }
    ]

    # Secondary / Organic Alternatives
    secondary_options = [
        {
            'name': 'Organic Enrichment Blend',
            'desc': 'Well-cured Vermicompost @ 3 tonnes/ha + 250 kg Neem Cake + Azotobacter/PSB biofertilizer (saves 25% synthetic urea).'
        },
        {
            'name': 'Balanced Water-Soluble Foliar Complex',
            'desc': 'NPK (19:19:19) @ 5g/L water sprayed during early flowering to supply instant macro-nutrients directly through stomata.'
        },
        {
            'name': 'Single Super Phosphate (SSP) Route',
            'desc': f"If DAP is unavailable, apply Single Super Phosphate (SSP @ {round(gap_p / 0.16, 1)} kg/ha) to supply both Phosphorus (16%) and Sulfur (11%)."
        }
    ]

    safety = """1. Chemical Application Safety: Always wear protective rubber gloves, eye goggles, and a face mask when handling chemical fertilizers.
2. Mixing Rules: Never mix Urea directly with Calcium Nitrate or Uncured Manure in the same applicator tank.
3. Soil Moisture Requirement: Never apply concentrated synthetic nitrogen to bone-dry soil; irrigate lightly within 24 hours of application to prevent ammonia scorching.
4. Storage: Store fertilizer bags off the ground on wooden pallets in a dry, well-ventilated shed away from children and livestock."""

    return {
        'crop_name': crop,
        'soil_type': soil_type,
        'target_n': t_n,
        'target_p': t_p,
        'target_k': t_k,
        'n_gap': gap_n,
        'p_gap': gap_p,
        'k_gap': gap_k,
        'primary_fertilizer': primary_combo,
        'dosage_guidance': f"Total per Hectare: Neem-Coated Urea: {urea_needed} kg | DAP: {dap_needed} kg | MOP: {mop_needed} kg",
        'reason_explanation': reason_text,
        'deficiency_summary': deficiency_summary,
        'application_schedule': schedule,
        'secondary_options': secondary_options,
        'safety_precautions': safety
    }
