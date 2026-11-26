from django.db import models
from django.contrib.auth.models import User

class CropInfo(models.Model):
    CATEGORY_CHOICES = [
        ('cereal', 'Cereals & Grains'),
        ('pulse', 'Pulses & Legumes'),
        ('cash', 'Cash & Commercial Crops'),
        ('fruit', 'Horticulture & Fruits'),
        ('vegetable', 'Vegetables'),
        ('plantation', 'Plantation & Beverages'),
    ]

    name = models.CharField(max_length=100, unique=True)
    scientific_name = models.CharField(max_length=150, blank=True, default='')
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='cereal')
    
    # Agronomic Optimal Limits
    optimal_n = models.FloatField(help_text='Optimal Nitrogen (kg/ha)', default=80)
    optimal_p = models.FloatField(help_text='Optimal Phosphorus (kg/ha)', default=45)
    optimal_k = models.FloatField(help_text='Optimal Potassium (kg/ha)', default=45)
    optimal_ph = models.FloatField(help_text='Optimal soil pH', default=6.5)
    optimal_temp = models.FloatField(help_text='Optimal average temperature (°C)', default=25.0)
    optimal_humidity = models.FloatField(help_text='Optimal relative humidity (%)', default=70.0)
    optimal_rainfall = models.FloatField(help_text='Optimal seasonal rainfall (mm)', default=800.0)
    
    growth_duration_days = models.PositiveIntegerField(help_text='Days from sowing to harvest', default=120)
    ideal_soil_type = models.CharField(max_length=150, default='Alluvial, Loamy soil with good organic drainage')
    water_requirement = models.CharField(max_length=50, default='Medium (500 - 800 mm)')
    
    description = models.TextField(blank=True, default='')
    fertilizer_tips = models.TextField(blank=True, default='')
    irrigation_tips = models.TextField(blank=True, default='')
    image_url = models.URLField(blank=True, default='')

    class Meta:
        ordering = ['name']
        verbose_name = 'Crop Information'
        verbose_name_plural = 'Crops Information Catalog'

    def __str__(self):
        return self.name

class CropRecommendation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='crop_recommendations')
    
    # Input environmental and soil data
    nitrogen = models.FloatField(help_text='Soil Nitrogen content in kg/ha')
    phosphorus = models.FloatField(help_text='Soil Phosphorus content in kg/ha')
    potassium = models.FloatField(help_text='Soil Potassium content in kg/ha')
    ph = models.FloatField(help_text='Soil pH scale (3.5 - 9.5)')
    temperature = models.FloatField(help_text='Mean temperature in °C')
    humidity = models.FloatField(help_text='Relative humidity in %')
    rainfall = models.FloatField(help_text='Expected seasonal rainfall in mm')
    soil_type = models.CharField(max_length=60, help_text='Soil texture classification')
    location = models.CharField(max_length=150, help_text='Farm locality / district')

    # Advisory outputs
    recommended_crop = models.CharField(max_length=100)
    confidence_score = models.FloatField(help_text='Evaluation match score in percentage (0 - 100)')
    alternative_crops = models.JSONField(default=list, help_text='List of top runner-up crops with scores')
    suitability_reason = models.TextField(help_text='Agronomic justification for recommendation')
    growing_conditions = models.JSONField(default=dict, help_text='Key parameters recommended for optimal yield')
    estimated_duration = models.CharField(max_length=100, default='90-120 days')
    fertilizer_suggestion = models.TextField()
    irrigation_suggestion = models.TextField()
    model_type = models.CharField(max_length=150, default='Agronomic Multi-Factor Evaluation Engine (ICAR-FAO Standard)')

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Crop Recommendation'
        verbose_name_plural = 'Crop Recommendations'

    def __str__(self):
        return f"{self.recommended_crop} ({self.confidence_score}%) for {self.user.username} - {self.created_at.strftime('%Y-%m-%d')}"
