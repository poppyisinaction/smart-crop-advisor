from django.db import models
from django.contrib.auth.models import User

class SoilAnalysis(models.Model):
    SOIL_CHOICES = [
        ('alluvial', 'Alluvial Soil'),
        ('black', 'Black / Regur Soil'),
        ('red', 'Red & Yellow Soil'),
        ('laterite', 'Laterite Soil'),
        ('sandy', 'Sandy / Arid Soil'),
        ('clay_loam', 'Clayey Loam'),
        ('peaty', 'Peaty / Organic Soil'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='soil_analyses')
    sample_name = models.CharField(max_length=120, default='Field Plot Sample', help_text='Plot identifier or field name')
    location = models.CharField(max_length=150, blank=True, default='')
    soil_type = models.CharField(max_length=50, choices=SOIL_CHOICES, default='alluvial')

    # Measured Nutrient Values
    nitrogen = models.FloatField(help_text='Available Nitrogen in kg/ha')
    phosphorus = models.FloatField(help_text='Available Phosphorus in kg/ha')
    potassium = models.FloatField(help_text='Available Potassium in kg/ha')
    ph = models.FloatField(help_text='Soil pH measurement')
    organic_carbon = models.FloatField(default=0.65, help_text='Soil Organic Carbon (SOC) percentage %')

    # Computed Diagnostics
    soil_health_score = models.IntegerField(help_text='Composite Health Index (0-100)')
    health_grade = models.CharField(max_length=40, default='Moderate')
    nitrogen_status = models.CharField(max_length=40)
    phosphorus_status = models.CharField(max_length=40)
    potassium_status = models.CharField(max_length=40)
    ph_status = models.CharField(max_length=50)
    organic_matter_status = models.CharField(max_length=40)
    
    recommendations = models.JSONField(default=list, help_text='Specific corrective management actions')

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Soil Health Analysis'
        verbose_name_plural = 'Soil Health Analyses'

    def __str__(self):
        return f"{self.sample_name} ({self.soil_health_score}/100) - {self.user.username}"
