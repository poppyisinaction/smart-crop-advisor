from django.db import models
from django.contrib.auth.models import User

class DiseaseDetection(models.Model):
    CROP_CHOICES = [
        ('tomato', 'Tomato'),
        ('potato', 'Potato'),
        ('rice', 'Rice (Paddy)'),
        ('corn', 'Corn / Maize'),
        ('apple', 'Apple'),
        ('grape', 'Grapevine'),
        ('cotton', 'Cotton'),
        ('wheat', 'Wheat'),
        ('other', 'Other Crop / Mixed Garden'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='disease_detections')
    image = models.ImageField(upload_to='disease_uploads/%Y/%m/', help_text='Uploaded leaf image')
    crop_name = models.CharField(max_length=40, choices=CROP_CHOICES, default='tomato')
    
    detected_disease = models.CharField(max_length=150)
    confidence_score = models.FloatField(help_text='Confidence rating (0.0 - 100.0%)')
    is_healthy = models.BooleanField(default=False)
    
    symptoms = models.TextField(help_text='Visual and anatomical manifestations')
    preventive_measures = models.TextField(help_text='Cultural practices and sanitation')
    treatment_options = models.TextField(help_text='Comprehensive disease management plan')
    organic_control = models.TextField(blank=True, default='')
    chemical_control = models.TextField(blank=True, default='')
    model_used = models.CharField(max_length=150, default='Leaf Pathology Diagnostic Service (Demonstration & Agronomic Rules)')
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Disease Detection Record'
        verbose_name_plural = 'Disease Detection Records'

    def __str__(self):
        return f"{self.detected_disease} ({self.confidence_score}%) - {self.user.username}"
