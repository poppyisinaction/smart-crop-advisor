"""
AI Agricultural Chatbot Service.
Connects securely to LLM APIs (Gemini / OpenAI) with an agronomic system prompt.
Includes an intelligent fallback knowledge engine if API keys are unset or network fails.
Always appends an expert verification disclaimer.
"""

import os
import requests
from django.conf import settings
from .models import ChatConversation, ChatMessage

SYSTEM_PROMPT = """You are Smart Crop Advisor AI, an expert digital agronomist, plant pathologist, and agricultural consultant.
Your role is to assist farmers, growers, and agricultural professionals with:
- Crop selection based on soil, climate, and water availability
- Soil health management, pH balancing, and organic carbon building
- Rational fertilizer usage, bio-fertilizers, and deficiency diagnosis
- Smart irrigation scheduling (drip, furrow, sprinkler)
- Pest and disease diagnostics with biological, cultural, and chemical controls
- Crop rotation strategies and seasonal calendars (Kharif, Rabi, Zaid)

Guidelines:
1. Provide practical, clear, and actionable advice with bullet points where appropriate.
2. If you are uncertain about local soil variants, climate micro-zones, or specific brand chemical dosages, explicitly acknowledge uncertainty.
3. Prioritize integrated pest management (IPM) and soil health restoration.
4. End every advice session reminding the farmer to verify inputs with their local agricultural extension officer (e.g. Krishi Vigyan Kendra / KVK).
"""

DISCLAIMER = "\n\n*⚠️ Disclaimer: AI agricultural advice provides general guidance. Always confirm with your local certified agricultural extension specialist or Krishi Vigyan Kendra (KVK) before applying chemical inputs.*"

import re

# Comprehensive Agronomic Fallback Knowledge Base
KNOWLEDGE_RULES = [
    {
        'keywords': ['crop', 'select', 'grow', 'what should i plant', 'choose crop', 'recommend'],
        'response': """### 🌾 Strategic Crop Selection Advice:
When selecting crops for your field, consider these core agronomic parameters:
1. **Soil Type & Depth:**
   - **Black/Clay Soils:** Cotton, Soybean, Chickpea, Wheat, Sugarcane.
   - **Alluvial Loams:** Rice, Wheat, Mustard, Vegetables, Potato.
   - **Sandy/Arid Soils:** Pearl Millet (Bajra), Cluster Beans, Watermelon.
   - **Red/Laterite Soils:** Groundnut, Pulses, Coffee, Cashew, Mango.
2. **Seasonal Window:**
   - **Kharif (Monsoon):** Rice, Maize, Cotton, Soybean, Pigeonpea.
   - **Rabi (Winter):** Wheat, Mustard, Chickpea, Barley, Potato.
   - **Zaid (Summer):** Moong, Cucumber, Watermelon, Fodder crops.
3. **Water Supply:**
   - Rainfed/Low Water: Sorghum, Bajra, Moth bean, Gram.
   - Assured Irrigation: Paddy, Sugarcane, Banana, Vegetables."""
    },
    {
        'keywords': ['fertilizer', 'urea', 'dap', 'npk', 'potash', 'manure', 'nutrient'],
        'response': """### 🧪 Balanced Fertilizer Management (4R Stewardship):
1. **Right Source & Ratio:**
   - Standard balanced N-P-K recommendation for cereals is **4:2:1** (e.g., 120:60:40 kg/ha).
   - Use **Neem-Coated Urea** to slow nitrogen leaching and volatilization.
   - Combine Single Super Phosphate (SSP) with legumes to provide both Phosphorus (16%) and Sulfur (11%).
2. **Right Time & Placement:**
   - Apply 100% of P & K, plus 30-50% of N as **basal dose** during final field preparation.
   - Top-dress the remaining nitrogen in 2-3 splits at active vegetative stages (e.g., tillering and panicle initiation).
3. **Biofertilizer Boosters:**
   - Inoculate with *Azotobacter* (cereals) or *Rhizobium* (legumes) to save up to 25% chemical nitrogen.
   - Use *Phosphate Solubilizing Bacteria (PSB)* to mobilize fixed soil phosphorus."""
    },
    {
        'keywords': ['pest', 'insect', 'caterpillar', 'aphid', 'aphids', 'borer', 'whitefly', 'whiteflies', 'armyworm'],
        'response': """### 🐛 Integrated Pest Management (IPM):
1. **Sucking Pests (Aphids, Jassids, Whiteflies):**
   - Install **Yellow Sticky Traps** (10-15 traps/acre) at canopy height.
   - Spray cold-pressed **Neem Oil 1500 ppm @ 3-5 ml/L** at initial nymph stage.
   - For severe infestation: Acetamiprid 20% SP @ 0.5g/L or Imidacloprid 17.8% SL @ 0.5ml/L.
2. **Stem Borers & Caterpillars (Fall Armyworm, Bollworm):**
   - Install Pheromone traps @ 5/acre for adult monitoring.
   - Release *Trichogramma* egg parasitoids.
   - Spray *Bacillus thuringiensis (Bt)* formulation @ 2g/L or Emamectin Benzoate 5% SG @ 0.4g/L."""
    },
    {
        'keywords': ['disease', 'blight', 'fungus', 'fungal', 'spot', 'rot', 'mildew', 'yellowing'],
        'response': """### 🛡️ Crop Disease Diagnostics & IPM Strategy:
1. **Fungal Blights & Leaf Spots:**
   - Characterized by concentric brown target rings (Early Blight) or water-soaked expanding patches (Late Blight).
   - **Biological:** Spray *Trichoderma viride* or *Pseudomonas fluorescens* @ 5-10g/L.
   - **Protective:** Spray Mancozeb 75% WP @ 2g/L or Copper Oxychloride 50% WP @ 2.5g/L.
2. **Powdery Mildew:**
   - White powder coating leaves. Spray Wettable Sulfur 80% WDG @ 2g/L or Hexaconazole 5% SC @ 1ml/L.
3. **Cultural Prophylaxis:**
   - Avoid overhead sprinkler irrigation during high humidity.
   - Space crops appropriately to ensure sunlight penetration and rapid foliage drying."""
    },
    {
        'keywords': ['soil', 'soil ph', 'acidity', 'acidic', 'alkaline', 'saline', 'organic carbon', 'soil test'],
        'response': """### 🔬 Soil Health & pH Reclamation:
1. **Acidic Soils (pH < 6.0):**
   - **Impact:** Aluminium toxicity, fixation of Phosphorus, calcium deficiency.
   - **Correction:** Incorporate **Agricultural Limestone (CaCO3)** or Dolomite @ 2 to 3 tonnes/ha 3 weeks before sowing.
2. **Alkaline/Sodic Soils (pH > 8.0):**
   - **Impact:** Iron/Zinc chlorosis, low water infiltration.
   - **Correction:** Apply **Agricultural Gypsum (Calcium Sulfate)** followed by light leaching with clean irrigation water.
3. **Boosting Soil Organic Carbon (SOC):**
   - Apply well-decomposed Farm Yard Manure (FYM) or Vermicompost @ 5 tonnes/ha.
   - Grow and incorporate green manure crops like **Sesbania (Dhaincha)** or Sunn hemp at 45 days."""
    },
    {
        'keywords': ['water', 'irrigate', 'irrigation', 'drip', 'sprinkler', 'drainage'],
        'response': """### 💧 Smart Irrigation & Water Conservation:
1. **Critical Crop Growth Stages:**
   - **Wheat:** Crown Root Initiation (21 days) and Flowering.
   - **Maize:** Tasseling and Silking.
   - **Paddy:** Active tillering and Panicle emergence.
   - **Gram/Pulses:** Branching and Pod formation (Avoid heavy watering at flowering!).
2. **Micro-Irrigation Advantages:**
   - Drip systems save 40-60% water and enable precise fertigation directly at root zones.
   - Apply water during early mornings or evenings to minimize evaporative loss.
3. **Moisture Conservation:**
   - Spread 2-3 inches of dry straw or crop residue mulch to preserve subsoil moisture."""
    },
    {
        'keywords': ['rotation', 'rotate', 'cycle', 'intercrop'],
        'response': """### 🔄 Crop Rotation & Intercropping Principles:
1. **Legume Integration:**
   - Alternate heavy nitrogen feeders (Paddy, Maize, Cotton) with nitrogen-fixing pulses (Chickpea, Moong, Pigeonpea).
2. **Root Depth Variation:**
   - Rotate deep-taprooted crops (Pigeonpea, Cotton) with shallow-fibrous rooted crops (Wheat, Onion) to extract nutrients from different soil strata.
3. **Disease Break Cycle:**
   - Never follow a solanaceous crop (Tomato, Brinjal, Potato, Chilli) with another solanaceous crop to prevent bacterial wilt and root-knot nematodes."""
    }
]

def query_gemini_api(messages_history: list, api_key: str) -> str:
    """Invokes Google Gemini API with conversational context."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    
    contents = []
    # Inject system instruction
    contents.append({
        "role": "user",
        "parts": [{"text": SYSTEM_PROMPT}]
    })
    contents.append({
        "role": "model",
        "parts": [{"text": "Understood. I am Smart Crop Advisor AI, ready to assist farmers with accurate agronomic guidance."}]
    })

    for msg in messages_history[-6:]:
        role = "user" if msg['sender'] == 'user' else "model"
        contents.append({
            "role": role,
            "parts": [{"text": msg['content']}]
        })

    payload = {
        "contents": contents,
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 800,
        }
    }
    
    resp = requests.post(url, json=payload, timeout=12)
    if resp.status_code == 200:
        data = resp.json()
        candidates = data.get('candidates', [])
        if candidates:
            parts = candidates[0].get('content', {}).get('parts', [])
            if parts:
                return parts[0].get('text', '')
    raise Exception(f"Gemini API returned status {resp.status_code}")

def query_openai_api(messages_history: list, api_key: str) -> str:
    """Invokes OpenAI API with conversational context."""
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    openai_msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in messages_history[-6:]:
        role = "user" if msg['sender'] == 'user' else "assistant"
        openai_msgs.append({"role": role, "content": msg['content']})

    payload = {
        "model": "gpt-4o-mini",
        "messages": openai_msgs,
        "temperature": 0.4,
        "max_tokens": 800
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=12)
    if resp.status_code == 200:
        data = resp.json()
        return data['choices'][0]['message']['content']
    raise Exception(f"OpenAI API returned status {resp.status_code}")

def get_fallback_agronomic_response(query: str) -> str:
    """Matches agricultural keywords against curated knowledge engine using regex word boundaries."""
    q_lower = query.lower()
    
    for rule in KNOWLEDGE_RULES:
        for kw in rule['keywords']:
            pattern = r'\b' + re.escape(kw) + r'\b'
            if re.search(pattern, q_lower):
                return rule['response']

    # General comprehensive response
    return f"""### 🌾 Smart Crop Advisor AI Assistance:
I have evaluated your query regarding: **"{query}"**.

For optimal farm management, I recommend:
1. **Soil & Climate Match:** Verify that the crop requirements align with your soil pH and seasonal temperatures.
2. **Nutrient Management:** Balance organic manures with targeted NPK supplements based on soil test results.
3. **Moisture & Drainage:** Avoid standing water around root crowns unless growing wetland paddy.
4. **Pest Scouting:** Inspect leaf undersides twice weekly for early signs of sucking pests or fungal lesions.

*Would you like detailed advice on soil testing, fertilizer dosages, or specific pest control measures? Feel free to ask!*"""

def process_chat_message(conversation: ChatConversation, user_text: str) -> str:
    """
    Handles user message submission, checks AI backend APIs, falls back to
    expert agronomic rules when needed, saves history, and returns formatted reply.
    """
    # 1. Save user message
    ChatMessage.objects.create(
        conversation=conversation,
        sender='user',
        content=user_text
    )

    # 2. Build history
    past_msgs = list(conversation.messages.order_by('timestamp').values('sender', 'content'))

    gemini_key = getattr(settings, 'GEMINI_API_KEY', '') or os.getenv('GEMINI_API_KEY', '')
    openai_key = getattr(settings, 'OPENAI_API_KEY', '') or os.getenv('OPENAI_API_KEY', '')

    ai_reply = ""
    is_fallback = False

    # Try Gemini API if key provided
    if gemini_key:
        try:
            ai_reply = query_gemini_api(past_msgs, gemini_key)
        except Exception:
            ai_reply = ""

    # Try OpenAI API if Gemini not used or failed
    if not ai_reply and openai_key:
        try:
            ai_reply = query_openai_api(past_msgs, openai_key)
        except Exception:
            ai_reply = ""

    # Fallback knowledge engine if neither API returned a response
    if not ai_reply:
        ai_reply = get_fallback_agronomic_response(user_text)
        is_fallback = True

    # Append standard disclaimer
    full_response = ai_reply.strip() + DISCLAIMER

    # 3. Save AI response
    ChatMessage.objects.create(
        conversation=conversation,
        sender='ai',
        content=full_response,
        is_fallback=is_fallback
    )

    # Update conversation title if default
    if conversation.title == 'Agronomy Advisory Session':
        words = user_text.split()[:5]
        conversation.title = " ".join(words).capitalize()
        conversation.save()

    return full_response
