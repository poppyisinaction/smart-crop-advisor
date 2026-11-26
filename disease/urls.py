from django.urls import path
from . import views

app_name = 'disease'

urlpatterns = [
    path('detect/', views.disease_detect_view, name='detect'),
    path('result/<int:pk>/', views.disease_result_view, name='result'),
    path('history/', views.disease_history_view, name='history'),
]
