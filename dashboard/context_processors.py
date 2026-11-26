from django.conf import settings

def global_context(request):
    """
    Context processor to supply platform metadata and quick status
    across all templates (including floating chatbot and nav bars).
    """
    return {
        'PLATFORM_NAME': 'Smart Crop Advisor AI',
        'PLATFORM_TAGLINE': 'Grow Smarter with AI-Powered Precision Agriculture',
        'AI_CHATBOT_READY': bool(settings.GEMINI_API_KEY or settings.OPENAI_API_KEY),
        'WEATHER_API_READY': bool(settings.OPENWEATHER_API_KEY),
    }
