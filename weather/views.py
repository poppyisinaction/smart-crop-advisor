from django.shortcuts import render
from .services import get_weather_advisory
from .models import WeatherSearch

def weather_view(request):
    user = request.user if request.user.is_authenticated else None
    profile = getattr(user, 'profile', None) if user else None
    
    # Default city from query param, user profile, or standard
    query_city = request.GET.get('city', '').strip()
    if not query_city:
        if profile and profile.farm_location:
            query_city = profile.farm_location
        else:
            query_city = 'Nagpur'

    weather_data = get_weather_advisory(query_city)

    # Save search log if successful and user is authenticated
    if weather_data.get('success') and user:
        try:
            WeatherSearch.objects.create(
                user=user,
                city=weather_data['city'],
                temperature=weather_data['temperature'],
                humidity=weather_data['humidity'],
                rainfall=weather_data['rainfall'],
                wind_speed=weather_data['wind_speed'],
                condition=weather_data['condition'],
                icon=weather_data['icon'],
                advisory_notes=weather_data['advisory']['spray_advice'],
                is_live=True
            )
        except Exception:
            pass

    past_searches = []
    if user:
        past_searches = WeatherSearch.objects.filter(user=user).order_by('-created_at')[:5]

    return render(request, 'weather/weather.html', {
        'weather': weather_data,
        'query_city': query_city,
        'past_searches': past_searches,
    })
