from django.urls import path
from . import views

app_name = 'crops'

urlpatterns = [
    path('recommend/', views.recommend_crop_view, name='recommend'),
    path('result/<int:pk>/', views.crop_result_view, name='result'),
    path('history/', views.crop_history_view, name='history'),
    path('catalog/', views.crop_catalog_view, name='catalog'),
    path('catalog/<str:name>/', views.crop_detail_view, name='detail'),
]
