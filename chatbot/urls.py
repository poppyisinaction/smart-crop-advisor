from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('', views.chat_page_view, name='chat_page'),
    path('api/send/', views.chat_message_api, name='api_send'),
    path('api/history/', views.chat_history_api, name='api_history'),
    path('api/clear/', views.chat_clear_api, name='api_clear'),
]
