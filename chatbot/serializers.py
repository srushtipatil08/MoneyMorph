"""
Serializers for chatbot API endpoints.
"""

from rest_framework import serializers
from .models import ChatLog


class ChatQuerySerializer(serializers.Serializer):
    """
    Serializer for incoming chat queries.
    """
    query = serializers.CharField(max_length=1000, required=True, help_text="User's question")
    session_id = serializers.CharField(max_length=100, required=False, allow_blank=True, help_text="Session ID for conversation context")


class ChatResponseSerializer(serializers.Serializer):
    """
    Serializer for chat bot responses.
    """
    response = serializers.CharField(help_text="AI-generated response")
    is_relevant = serializers.BooleanField(help_text="Whether query was finance-related")
    sources = serializers.ListField(
        child=serializers.CharField(),
        help_text="Knowledge base sources used"
    )
    timestamp = serializers.DateTimeField(help_text="Response timestamp")
    response_time_ms = serializers.IntegerField(help_text="Time taken to generate response")


class ChatLogSerializer(serializers.ModelSerializer):
    """
    Serializer for chat log history.
    """
    username = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatLog
        fields = [
            'id',
            'username',
            'user_query',
            'bot_response',
            'is_relevant',
            'response_time_ms',
            'timestamp',
            'session_id'
        ]
        read_only_fields = fields
    
    def get_username(self, obj):
        """Get username or 'Anonymous' for chat log."""
        return obj.user.username if obj.user else 'Anonymous'
