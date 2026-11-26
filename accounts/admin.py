from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'farm_location', 'primary_soil_type', 'farm_size_acres', 'experience_years', 'created_at')
    list_filter = ('primary_soil_type', 'created_at')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'user__email', 'farm_location')
    readonly_fields = ('created_at', 'updated_at')
