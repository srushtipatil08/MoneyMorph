from django.contrib import admin
from .models import InvestmentPlan


@admin.register(InvestmentPlan)
class InvestmentPlanAdmin(admin.ModelAdmin):
    """Admin interface for Investment Plans"""
    
    list_display = ('id', 'user', 'get_profile_summary', 'created_at')
    list_filter = ('created_at', 'profile')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Profile Data', {
            'fields': ('profile',)
        }),
        ('Selections', {
            'fields': ('selections',)
        }),
        ('Allocation Results', {
            'fields': ('allocation', 'projections')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        # Prevent manual creation via admin (should use form)
        return False
