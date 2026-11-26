from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('dashboard/', views.user_dashboard_view, name='user_dashboard'),
    path('knowledge/', views.knowledge_list_view, name='knowledge_list'),
    path('knowledge/<slug:slug>/', views.knowledge_detail_view, name='knowledge_detail'),
]
