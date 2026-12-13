"""
URL configuration for chatbot API endpoints.
"""

from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    # Main chat endpoint
    path('ask/', views.chat_ask, name='chat_ask'),
    
    # Chat history
    path('logs/', views.chat_logs, name='chat_logs'),
    
    # Admin endpoints
    path('rebuild/', views.rebuild_knowledge_base, name='rebuild_knowledge_base'),
    
    # Health check
    path('health/', views.chat_health, name='chat_health'),
]
