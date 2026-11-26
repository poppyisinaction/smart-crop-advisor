from django.contrib import admin
from .models import CropInfo, CropRecommendation

@admin.register(CropInfo)
class CropInfoAdmin(admin.ModelAdmin):
    list_display = ('name', 'scientific_name', 'category', 'growth_duration_days', 'optimal_temp', 'optimal_rainfall')
    list_filter = ('category',)
    search_fields = ('name', 'scientific_name', 'description')

@admin.register(CropRecommendation)
class CropRecommendationAdmin(admin.ModelAdmin):
    list_display = ('recommended_crop', 'user', 'confidence_score', 'location', 'soil_type', 'created_at')
    list_filter = ('recommended_crop', 'soil_type', 'created_at')
    search_fields = ('user__username', 'recommended_crop', 'location')
    readonly_fields = ('created_at',)
