from django.contrib import admin
from .models import FertilizerRecommendation

@admin.register(FertilizerRecommendation)
class FertilizerRecommendationAdmin(admin.ModelAdmin):
    list_display = ('crop_name', 'user', 'soil_type', 'crop_stage', 'created_at')
    list_filter = ('crop_name', 'crop_stage', 'created_at')
    search_fields = ('crop_name', 'user__username', 'primary_fertilizer')
    readonly_fields = ('created_at',)
