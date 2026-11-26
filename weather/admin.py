from django.contrib import admin
from .models import WeatherSearch

@admin.register(WeatherSearch)
class WeatherSearchAdmin(admin.ModelAdmin):
    list_display = ('city', 'user', 'temperature', 'humidity', 'wind_speed', 'is_live', 'created_at')
    list_filter = ('is_live', 'created_at')
    search_fields = ('city', 'user__username', 'condition')
    readonly_fields = ('created_at',)
