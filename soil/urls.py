from django.urls import path
from . import views

app_name = 'soil'

urlpatterns = [
    path('analyze/', views.soil_analysis_view, name='analyze'),
    path('result/<int:pk>/', views.soil_result_view, name='result'),
    path('history/', views.soil_history_view, name='history'),
]
