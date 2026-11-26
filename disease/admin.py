from django.contrib import admin
from .models import DiseaseDetection

@admin.register(DiseaseDetection)
class DiseaseDetectionAdmin(admin.ModelAdmin):
    list_display = ('detected_disease', 'user', 'crop_name', 'confidence_score', 'is_healthy', 'created_at')
    list_filter = ('crop_name', 'is_healthy', 'created_at')
    search_fields = ('detected_disease', 'user__username', 'crop_name')
    readonly_fields = ('created_at',)
