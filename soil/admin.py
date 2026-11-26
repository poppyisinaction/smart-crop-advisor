from django.contrib import admin
from .models import SoilAnalysis

@admin.register(SoilAnalysis)
class SoilAnalysisAdmin(admin.ModelAdmin):
    list_display = ('sample_name', 'user', 'soil_health_score', 'health_grade', 'ph_status', 'created_at')
    list_filter = ('health_grade', 'soil_type', 'created_at')
    search_fields = ('sample_name', 'user__username', 'location')
    readonly_fields = ('created_at',)
