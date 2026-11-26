"""
Agro-Meteorological Service.
Fetches real-time weather from OpenWeatherMap backend API.
Generates crop and field advisory based on live temperature, humidity, wind, and precipitation.
Provides clear error handling when the weather API is unconfigured or unreachable.
"""

import os
import requests
from django.conf import settings
from typing import Dict, Any

def generate_agricultural_advisory(temp: float, humidity: float, wind: float, rain: float, condition: str) -> Dict[str, Any]:
    """Generates farming suggestions based on current weather parameters."""
    advisories = []

    # 1. Chemical and Foliar Spray Advisory
    if wind > 18.0:
        spray_status = "Unfavorable (High Wind Drift)"
        spray_advice = "Avoid foliar herbicide or pesticide spraying; wind speeds exceed 18 km/h and will cause excessive chemical drift to non-target areas."
        spray_badge = "danger"
    elif rain > 0.5:
        spray_status = "Unfavorable (Imminent Rain Washoff)"
        spray_advice = "Delay pesticide application; rainfall will wash away protective chemical films before systemic absorption."
        spray_badge = "danger"
    elif temp > 34.0:
        spray_status = "Restricted (Heat Evaporation)"
        spray_advice = "Spray only during early morning (before 8 AM) or evening hours to avoid rapid droplet evaporation and phytotoxicity."
        spray_badge = "warning"
    else:
        spray_status = "Optimal Spraying Window"
        spray_advice = "Mild winds and moderate temperature create ideal conditions for foliar nutrient sprays, bio-pesticides, and weed control."
        spray_badge = "success"

    # 2. Irrigation Scheduling Advice
    if rain >= 15.0:
        irrigation_advice = "Heavy rainfall detected. Suspend all canal/borewell irrigation. Ensure surface drainage channels are clear to prevent waterlogging around root zones."
    elif rain >= 5.0:
        irrigation_advice = "Light rainfall received. Postpone scheduled irrigation for 48 hours and check soil root-zone moisture before next watering."
    elif temp > 32.0 and humidity < 40.0:
        irrigation_advice = "High atmospheric evaporative demand. Provide light, frequent irrigation (preferably through drip or furrow) to prevent moisture stress and blossom drop."
    else:
        irrigation_advice = "Normal seasonal irrigation interval recommended. Maintain consistent soil moisture at key developmental stages."

    # 3. Pest & Fungal Risk Advisory
    if humidity > 78.0 and 20.0 <= temp <= 30.0:
        pest_risk = "High Fungal Infection Risk"
        pest_advice = "Warm humid conditions favor blast, downy mildew, and anthracnose spore germination. Inspect lower foliage and prepare prophylactic bio-fungicide sprays."
        pest_badge = "warning"
    elif temp > 35.0:
        pest_risk = "Mite & Sucking Pest Alert"
        pest_advice = "Hot and dry conditions accelerate spider mite and thrips reproduction. Scout vegetative leaf margins regularly."
        pest_badge = "warning"
    else:
        pest_risk = "Low Fungal Inoculum Pressure"
        pest_advice = "Environmental pressure is currently low. Maintain routine farm scouting."
        pest_badge = "success"

    return {
        'spray_status': spray_status,
        'spray_advice': spray_advice,
        'spray_badge': spray_badge,
        'irrigation_advice': irrigation_advice,
        'pest_risk': pest_risk,
        'pest_advice': pest_advice,
        'pest_badge': pest_badge,
    }

def get_weather_advisory(city_name: str) -> Dict[str, Any]:
    """
    Queries OpenWeatherMap API via backend.
    If the API is unavailable, returns a clear error message as strictly required.
    """
    clean_city = city_name.strip() if city_name else "Pune"
    api_key = getattr(settings, 'OPENWEATHER_API_KEY', '') or os.getenv('OPENWEATHER_API_KEY', '')

    if not api_key:
        return {
            'success': False,
            'city': clean_city,
            'error_message': "Live Weather API is currently unconfigured. Set 'OPENWEATHER_API_KEY' in your environment or .env file to enable live satellite meteorological tracking.",
            'is_live': False,
        }

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        'q': clean_city,
        'appid': api_key,
        'units': 'metric'
    }

    try:
        response = requests.get(url, params=params, timeout=8)
        if response.status_code == 200:
            data = response.json()
            main = data.get('main', {})
            weather_desc = data.get('weather', [{}])[0]
            wind = data.get('wind', {})
            rain_data = data.get('rain', {})

            temp = round(float(main.get('temp', 25.0)), 1)
            humidity = float(main.get('humidity', 60.0))
            wind_speed = round(float(wind.get('speed', 3.0)) * 3.6, 1)  # convert m/s to km/h
            rain_mm = float(rain_data.get('1h', rain_data.get('3h', 0.0)))
            condition = weather_desc.get('description', 'Clear sky').capitalize()
            icon = weather_desc.get('icon', '02d')
            country = data.get('sys', {}).get('country', '')

            advisory = generate_agricultural_advisory(temp, humidity, wind_speed, rain_mm, condition)

            return {
                'success': True,
                'city': f"{data.get('name', clean_city)}, {country}".strip(', '),
                'temperature': temp,
                'feels_like': round(float(main.get('feels_like', temp)), 1),
                'humidity': humidity,
                'rainfall': rain_mm,
                'wind_speed': wind_speed,
                'pressure': main.get('pressure', 1013),
                'condition': condition,
                'icon': icon,
                'icon_url': f"https://openweathermap.org/img/wn/{icon}@2x.png",
                'is_live': True,
                'advisory': advisory,
            }
        elif response.status_code == 404:
            return {
                'success': False,
                'city': clean_city,
                'error_message': f"Location '{clean_city}' could not be found. Please check spelling or enter a major district city.",
                'is_live': False,
            }
        else:
            return {
                'success': False,
                'city': clean_city,
                'error_message': f"Weather service responded with error code {response.status_code}. Please try again later.",
                'is_live': False,
            }
    except Exception as exc:
        return {
            'success': False,
            'city': clean_city,
            'error_message': f"Unable to reach live weather provider: {str(exc)}. Please check your internet connection.",
            'is_live': False,
        }
