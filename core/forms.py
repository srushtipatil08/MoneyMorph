"""
Forms for MoneyMorph Investment Onboarding

Handles user input for investment profile and allocation preferences.
"""

from django import forms
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from .constants import (
    RISK_LEVEL_CHOICES,
    TOP_LEVEL_CHOICES,
    MF_SUB_CHOICES,
    STOCK_SUB_CHOICES,
    MODE_CHOICES
)


class OnboardingForm(forms.Form):
    """
    Multi-step form for collecting investment profile and preferences.
    
    Supports progressive disclosure for nested MF and Stock selections.
    """
    
    # === PLAN DETAILS ===
    plan_name = forms.CharField(
        label='Plan Name (Optional)',
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., Retirement Plan 2025'
        }),
        help_text='Give your plan a name (leave blank to auto-generate)'
    )
    
    # === PROFILE SECTION ===
    age = forms.IntegerField(
        label='Your Age',
        min_value=18,
        max_value=120,
        required=True,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your age'
        }),
        help_text='Must be 18 or older',
        error_messages={
            'required': 'Age is required.',
            'min_value': 'You must be at least 18 years old.',
            'max_value': 'Please enter a valid age (max 120).'
        }
    )
    
    lump_sum = forms.DecimalField(
        label='Lump Sum Amount (₹)',
        min_value=Decimal('1000.00'),
        max_value=Decimal('10000000000.00'),  # 1000 crores max
        max_digits=18,
        decimal_places=2,
        required=True,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '100000',
            'step': '1000'
        }),
        help_text='Minimum ₹1,000',
        error_messages={
            'required': 'Lump sum amount is required.',
            'min_value': 'Minimum amount is ₹1,000.',
            'max_value': 'Amount too large. Please enter a reasonable value.',
            'invalid': 'Please enter a valid amount.'
        }
    )
    
    tenure_years = forms.IntegerField(
        label='Investment Tenure (Years)',
        min_value=1,
        max_value=50,
        required=True,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '10'
        }),
        help_text='How long will you invest? (1-50 years)',
        error_messages={
            'required': 'Investment tenure is required.',
            'min_value': 'Minimum tenure is 1 year.',
            'max_value': 'Maximum tenure is 50 years.'
        }
    )
    
    risk_level = forms.ChoiceField(
        label='Risk Tolerance',
        choices=RISK_LEVEL_CHOICES,
        initial='moderate',
        required=True,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        }),
        help_text='Choose your comfort level with market volatility'
    )
    
    # === INCOME & EXPENSES (OPTIONAL) ===
    other_income_total = forms.DecimalField(
        label='Other Annual Income (₹)',
        min_value=Decimal('0.00'),
        max_digits=18,
        decimal_places=2,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0'
        }),
        help_text='Optional: Other sources of income per year'
    )
    
    monthly_allowance = forms.DecimalField(
        label='Monthly Savings/Allowance (₹)',
        min_value=Decimal('0.00'),
        max_digits=18,
        decimal_places=2,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0'
        }),
        help_text='Optional: Amount you can save monthly'
    )
    
    monthly_needs = forms.DecimalField(
        label='Monthly Expenses (₹)',
        min_value=Decimal('0.00'),
        max_digits=18,
        decimal_places=2,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0'
        }),
        help_text='Optional: Your monthly expenses'
    )
    
    # === TOP-LEVEL INVESTMENT CHOICES ===
    top_choices = forms.MultipleChoiceField(
        label='Investment Categories',
        choices=TOP_LEVEL_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input'
        }),
        help_text='Select at least one category',
        error_messages={
            'required': 'Please select at least one investment category.',
            'invalid_choice': 'Invalid investment category selected.'
        }
    )
    
    # === MUTUAL FUNDS SUB-SELECTION ===
    mf_mode = forms.ChoiceField(
        label='Mutual Funds Mode',
        choices=MODE_CHOICES,
        initial='auto',
        required=False,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        }),
        help_text='Auto: Algorithm selects based on risk profile | Manual: Choose specific MF types'
    )
    
    mf_choices = forms.MultipleChoiceField(
        label='Mutual Fund Types',
        choices=MF_SUB_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input'
        }),
        help_text='Select specific MF categories (Manual mode only)'
    )
    
    # === STOCKS SUB-SELECTION ===
    stocks_mode = forms.ChoiceField(
        label='Stocks Mode',
        choices=MODE_CHOICES,
        initial='auto',
        required=False,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        }),
        help_text='Auto: Algorithm selects based on risk profile | Manual: Choose specific stock types'
    )
    
    stock_choices = forms.MultipleChoiceField(
        label='Stock Types',
        choices=STOCK_SUB_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input'
        }),
        help_text='Select specific stock categories (Manual mode only)'
    )
    
    def clean_lump_sum(self):
        """Validate lump sum is positive"""
        lump_sum = self.cleaned_data.get('lump_sum')
        if lump_sum and lump_sum <= 0:
            raise forms.ValidationError('Lump sum must be greater than zero.')
        return lump_sum
    
    def clean_top_choices(self):
        """Ensure at least one top-level choice is selected"""
        top_choices = self.cleaned_data.get('top_choices')
        if not top_choices:
            raise forms.ValidationError('Please select at least one investment category.')
        return top_choices
    
    def clean(self):
        """
        Cross-field validation:
        - If MF is selected and manual mode with no choices, treat as auto
        - If Stocks is selected and manual mode with no choices, treat as auto
        """
        cleaned_data = super().clean()
        top_choices = cleaned_data.get('top_choices', [])
        
        # MF validation
        if 'mf' in top_choices:
            mf_mode = cleaned_data.get('mf_mode', 'auto')
            mf_choices = cleaned_data.get('mf_choices', [])
            
            if mf_mode == 'manual' and not mf_choices:
                # Fall back to auto if manual selected but no choices made
                cleaned_data['mf_mode'] = 'auto'
                self.add_error(
                    'mf_choices',
                    'No MF types selected. Switching to Auto mode.'
                )
        
        # Stocks validation
        if 'stocks' in top_choices:
            stocks_mode = cleaned_data.get('stocks_mode', 'auto')
            stock_choices = cleaned_data.get('stock_choices', [])
            
            if stocks_mode == 'manual' and not stock_choices:
                # Fall back to auto if manual selected but no choices made
                cleaned_data['stocks_mode'] = 'auto'
                self.add_error(
                    'stock_choices',
                    'No stock types selected. Switching to Auto mode.'
                )
        
        return cleaned_data
