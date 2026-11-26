from django.urls import path
from . import views

app_name = 'fertilizer'

urlpatterns = [
    path('calculate/', views.fertilizer_recommend_view, name='calculate'),
    path('result/<int:pk>/', views.fertilizer_result_view, name='result'),
    path('history/', views.fertilizer_history_view, name='history'),
]
