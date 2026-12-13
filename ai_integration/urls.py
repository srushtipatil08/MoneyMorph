"""
URL configuration for AI Integration app.
"""

from django.urls import path
from . import views

app_name = 'ai_integration'

urlpatterns = [
    path('', views.chat_response, name='chat_response'),
]
