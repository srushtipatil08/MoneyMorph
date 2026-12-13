from django.contrib import admin
from .models import ChatLog


@admin.register(ChatLog)
class ChatLogAdmin(admin.ModelAdmin):
    """
    Admin interface for viewing chat logs.
    """
    list_display = ['id', 'get_username', 'query_preview', 'is_relevant', 'response_time_ms', 'timestamp']
    list_filter = ['is_relevant', 'timestamp']
    search_fields = ['user_query', 'bot_response', 'user__username']
    readonly_fields = ['user', 'user_query', 'bot_response', 'is_relevant', 'response_time_ms', 'timestamp', 'session_id']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    
    def get_username(self, obj):
        """Get username for display."""
        return obj.user.username if obj.user else 'Anonymous'
    get_username.short_description = 'User'
    
    def query_preview(self, obj):
        """Show query preview."""
        return obj.user_query[:100] + '...' if len(obj.user_query) > 100 else obj.user_query
    query_preview.short_description = 'Query'
    
    def has_add_permission(self, request):
        """Disable manual addition of chat logs."""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Disable editing of chat logs."""
        return False
