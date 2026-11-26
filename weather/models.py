from django.db import models
from django.contrib.auth.models import User

class WeatherSearch(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='weather_searches')
    city = models.CharField(max_length=120)
    temperature = models.FloatField(help_text='Temperature in °C')
    humidity = models.FloatField(help_text='Relative humidity in %')
    rainfall = models.FloatField(default=0.0, help_text='Precipitation in mm')
    wind_speed = models.FloatField(help_text='Wind velocity in km/h')
    condition = models.CharField(max_length=100)
    icon = models.CharField(max_length=40, default='02d')
    advisory_notes = models.TextField(blank=True, default='')
    is_live = models.BooleanField(default=True, help_text='True if retrieved from live weather API')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Weather Query Record'
        verbose_name_plural = 'Weather Query Records'

    def __str__(self):
        user_str = self.user.username if self.user else "Anonymous"
        return f"{self.city} ({self.temperature}°C) - {user_str}"
