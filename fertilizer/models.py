from django.db import models
from django.contrib.auth.models import User

class FertilizerRecommendation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fertilizer_recommendations')
    crop_name = models.CharField(max_length=100)
    soil_type = models.CharField(max_length=60, default='alluvial')
    crop_stage = models.CharField(max_length=60, default='basal')

    nitrogen = models.FloatField(help_text='Measured soil N in kg/ha')
    phosphorus = models.FloatField(help_text='Measured soil P in kg/ha')
    potassium = models.FloatField(help_text='Measured soil K in kg/ha')

    target_n = models.FloatField()
    target_p = models.FloatField()
    target_k = models.FloatField()

    n_gap = models.FloatField()
    p_gap = models.FloatField()
    k_gap = models.FloatField()

    primary_fertilizer = models.CharField(max_length=200)
    dosage_guidance = models.TextField()
    reason_explanation = models.TextField()
    deficiency_summary = models.JSONField(default=dict)
    secondary_options = models.JSONField(default=list)
    application_schedule = models.JSONField(default=list)
    safety_precautions = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Fertilizer Recommendation'
        verbose_name_plural = 'Fertilizer Recommendations'

    def __str__(self):
        return f"{self.crop_name} Nutrition Plan - {self.user.username} ({self.created_at.strftime('%Y-%m-%d')})"
