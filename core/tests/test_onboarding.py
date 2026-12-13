"""
Tests for MoneyMorph Investment Onboarding

Tests form validation, allocation calculations, and edge cases.
"""

from django.test import TestCase
from decimal import Decimal
from core.forms import OnboardingForm
from core.utils import normalize_weights, calculate_allocation
from core.constants import RISK_PROFILES


class OnboardingFormTests(TestCase):
    """Test OnboardingForm validation"""
    
    def test_valid_form(self):
        """Test form with valid data"""
        data = {
            'age': 30,
            'lump_sum': Decimal('100000.00'),
            'tenure_years': 10,
            'risk_level': 'moderate',
            'top_choices': ['fd', 'mf'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto'
        }
        form = OnboardingForm(data=data)
        self.assertTrue(form.is_valid())
    
    def test_invalid_lump_sum_negative(self):
        """Test form rejects negative lump sum"""
        data = {
            'age': 30,
            'lump_sum': Decimal('-1000.00'),
            'tenure_years': 10,
            'risk_level': 'moderate',
            'top_choices': ['fd']
        }
        form = OnboardingForm(data=data)
        self.assertFalse(form.is_valid())
    
    def test_invalid_no_top_choices(self):
        """Test form requires at least one top choice"""
        data = {
            'age': 30,
            'lump_sum': Decimal('100000.00'),
            'tenure_years': 10,
            'risk_level': 'moderate',
            'top_choices': []
        }
        form = OnboardingForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('top_choices', form.errors)
    
    def test_manual_mf_no_choices_falls_back_to_auto(self):
        """Test manual MF mode with no choices falls back to auto"""
        data = {
            'age': 30,
            'lump_sum': Decimal('100000.00'),
            'tenure_years': 10,
            'risk_level': 'moderate',
            'top_choices': ['mf'],
            'mf_mode': 'manual',
            'mf_choices': []
        }
        form = OnboardingForm(data=data)
        # Form is valid, but will have changed mode to auto
        form.is_valid()
        self.assertEqual(form.cleaned_data['mf_mode'], 'auto')


class NormalizeWeightsTests(TestCase):
    """Test weight normalization"""
    
    def test_normalize_basic(self):
        """Test basic normalization"""
        weights = {'a': 0.6, 'b': 0.3, 'c': 0.1}
        result = normalize_weights(weights)
        self.assertAlmostEqual(sum(result.values()), 1.0, places=10)
        self.assertAlmostEqual(result['a'], 0.6, places=10)
    
    def test_normalize_removes_zeros(self):
        """Test normalization removes zero weights"""
        weights = {'a': 0.6, 'b': 0.3, 'c': 0.0}
        result = normalize_weights(weights)
        self.assertNotIn('c', result)
        self.assertAlmostEqual(sum(result.values()), 1.0, places=10)
    
    def test_normalize_empty_raises_error(self):
        """Test normalize raises error on empty dict"""
        weights = {}
        with self.assertRaises(ValueError):
            normalize_weights(weights)


class AllocationCalculationTests(TestCase):
    """Test allocation calculation logic"""
    
    def test_simple_fd_only_safe(self):
        """Test simple FD-only allocation with safe profile"""
        profile = {
            'lump_sum': 100000.0,
            'tenure_years': 10,
            'risk_level': 'safe'
        }
        selections = {
            'top_choices': ['fd'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto'
        }
        
        result = calculate_allocation(profile, selections)
        
        # Should allocate 100% to FD
        self.assertIn('fd', result['amounts'])
        self.assertAlmostEqual(result['amounts']['fd'], 100000.0, places=2)
        self.assertAlmostEqual(result['final_weights']['fd'], 1.0, places=4)
    
    def test_multi_asset_moderate(self):
        """Test multi-asset allocation with moderate risk"""
        profile = {
            'lump_sum': 100000.0,
            'tenure_years': 10,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': ['fd', 'mf', 'stocks'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto'
        }
        
        result = calculate_allocation(profile, selections)
        
        # Should have multiple assets
        self.assertGreater(len(result['amounts']), 1)
        
        # Total amounts should equal lump sum (with rounding)
        total_amount = sum(result['amounts'].values())
        self.assertAlmostEqual(total_amount, 100000.0, places=0)
        
        # Weights should sum to 1.0 (allow small rounding error)
        total_weight = sum(result['final_weights'].values())
        self.assertAlmostEqual(total_weight, 1.0, places=3)
        
        # Should have projections
        self.assertIn('projections', result)
        self.assertIn('totals', result)
    
    def test_mf_manual_selection(self):
        """Test MF with manual selection"""
        profile = {
            'lump_sum': 100000.0,
            'tenure_years': 5,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': ['mf'],
            'mf_mode': 'manual',
            'mf_choices': ['mf_large', 'mf_flexi'],
            'stocks_mode': 'auto'
        }
        
        result = calculate_allocation(profile, selections)
        
        # Should only have selected MF types
        mf_assets = [k for k in result['amounts'].keys() if k.startswith('mf_')]
        self.assertIn('mf_large', mf_assets)
        self.assertIn('mf_flexi', mf_assets)
        
        # Should not have other MF types
        self.assertNotIn('mf_small', mf_assets)
    
    def test_projections_growth(self):
        """Test that projections show growth over time"""
        profile = {
            'lump_sum': 100000.0,
            'tenure_years': 10,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': ['fd'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto'
        }
        
        result = calculate_allocation(profile, selections)
        
        # Future value should be greater than invested
        self.assertGreater(
            result['totals']['total_future'],
            result['totals']['invested']
        )
        
        # Effective return should be positive
        self.assertGreater(result['totals']['effective_return_pct'], 0)
    
    def test_invalid_no_choices_raises_error(self):
        """Test that no top choices raises error"""
        profile = {
            'lump_sum': 100000.0,
            'tenure_years': 10,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': [],
            'mf_mode': 'auto',
            'stocks_mode': 'auto'
        }
        
        with self.assertRaises(ValueError):
            calculate_allocation(profile, selections)
    
    def test_zero_lump_sum_raises_error(self):
        """Test that zero lump sum raises error"""
        profile = {
            'lump_sum': 0.0,
            'tenure_years': 10,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': ['fd'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto'
        }
        
        with self.assertRaises(ValueError):
            calculate_allocation(profile, selections)
