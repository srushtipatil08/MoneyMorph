from django.db import models
from django.contrib.auth.models import User


class InvestmentPlan(models.Model):
    """
    Stores a user's investment allocation plan.
    
    Supports both authenticated users and guest sessions (user=NULL for guests).
    Stores profile data, user selections, calculated allocations, and projections.
    """
    user = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name='investment_plans',
        help_text="User who created this plan. NULL for guest sessions."
    )
    
    # User profile data (age, lump sum, tenure, risk level, incomes, expenses)
    profile = models.JSONField(
        help_text="User profile: age, lump_sum, tenure_years, risk_level, other_income_total, monthly_allowance, monthly_needs"
    )
    
    # User's investment selections (top-level choices and nested sub-choices)
    selections = models.JSONField(
        help_text="Selected assets: top_choices, mf_mode, mf_choices, stocks_mode, stock_choices"
    )
    
    # Calculated allocation (weights and amounts per asset)
    allocation = models.JSONField(
        help_text="Final allocation: {asset: {weight: float, amount: float}}"
    )
    
    # Future value projections per asset
    projections = models.JSONField(
        help_text="Projections: {asset: {future_value: float, real_value: float}}, totals"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this plan was created"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Last modification time"
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Investment Plan'
        verbose_name_plural = 'Investment Plans'
    
    def __str__(self):
        user_str = self.user.username if self.user else 'Guest'
        return f"{user_str} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    def get_profile_summary(self):
        """Return a formatted summary of the profile for admin display"""
        if not self.profile:
            return "No profile data"
        
        lump_sum = self.profile.get('lump_sum', 0)
        tenure = self.profile.get('tenure_years', 0)
        risk = self.profile.get('risk_level', 'N/A')
        
        return f"₹{lump_sum:,.0f} | {tenure}y | {risk.title()}"
    
    get_profile_summary.short_description = 'Profile Summary'
