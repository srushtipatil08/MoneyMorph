from django.db import models
from django.contrib.auth.models import User


class ChatLog(models.Model):
    """
    Stores conversation history between users and the AI chatbot.
    Used for analytics, improving responses, and user experience.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='chat_logs',
        help_text="User who asked the question (NULL for anonymous)"
    )
    
    user_query = models.TextField(
        help_text="Question or message from the user"
    )
    
    bot_response = models.TextField(
        help_text="AI-generated response"
    )
    
    is_relevant = models.BooleanField(
        default=True,
        help_text="Whether the query was finance-related"
    )
    
    response_time_ms = models.IntegerField(
        null=True,
        blank=True,
        help_text="Time taken to generate response in milliseconds"
    )
    
    timestamp = models.DateTimeField(
        auto_now_add=True,
        help_text="When this conversation happened"
    )
    
    session_id = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Session ID for grouping related conversations"
    )
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Chat Log'
        verbose_name_plural = 'Chat Logs'
        indexes = [
            models.Index(fields=['-timestamp']),
            models.Index(fields=['user', '-timestamp']),
            models.Index(fields=['session_id']),
        ]
    
    def __str__(self):
        user_str = self.user.username if self.user else 'Anonymous'
        query_preview = self.user_query[:50] + '...' if len(self.user_query) > 50 else self.user_query
        return f"{user_str} - {query_preview}"
