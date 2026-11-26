"""
URL configuration for Smart Crop Advisor AI project.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('dashboard.urls')),
    path('accounts/', include('accounts.urls')),
    path('crops/', include('crops.urls')),
    path('soil/', include('soil.urls')),
    path('disease/', include('disease.urls')),
    path('chatbot/', include('chatbot.urls')),
    path('weather/', include('weather.urls')),
    path('fertilizer/', include('fertilizer.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

admin.site.site_header = "Smart Crop Advisor AI Admin"
admin.site.site_title = "Smart Crop Advisor AI Portal"
admin.site.index_title = "Agricultural Platform Administration"
