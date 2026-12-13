"""
Views for AI integration - Now using Hugging Face via chatbot app.
This module is kept for compatibility but redirects to the main chatbot.
"""

from django.shortcuts import render, redirect


def chat_response(request):
    """
    Redirect to the main dashboard with chatbot widget.
    The chatbot functionality is now handled by the chatbot app using Hugging Face.
    """
    return redirect('dashboard')
