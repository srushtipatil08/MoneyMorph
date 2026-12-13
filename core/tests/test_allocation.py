"""
Unit tests for investment allocation calculation logic.

Tests weight normalization, allocation calculations, and projection math.
"""

from django.test import TestCase
from decimal import Decimal
from core.utils import normalize_weights, calculate_allocation
from core.constants import ASSET_RETURNS


class NormalizeWeightsTests(TestCase):
    """Test weight normalization function"""
    
    def test_basic_normalization(self):
        """Test that weights are normalized to sum to 1.0"""
        weights = {'a': 0.6, 'b': 0.4}
        result = normalize_weights(weights)
        self.assertAlmostEqual(sum(result.values()), 1.0, places=10)
    
    def test_removes_zero_weights(self):
        """Test that zero weights are removed"""
        weights = {'a': 0.6, 'b': 0.0, 'c': 0.4}
        result = normalize_weights(weights)
        self.assertNotIn('b', result)
        self.assertAlmostEqual(sum(result.values()), 1.0, places=10)
    
    def test_removes_negative_weights(self):
        """Test that negative weights are removed"""
        weights = {'a': 0.6, 'b': -0.1, 'c': 0.4}
        result = normalize_weights(weights)
        self.assertNotIn('b', result)
    
    def test_raises_on_empty(self):
        """Test that ValueError is raised for empty or zero weights"""
        with self.assertRaises(ValueError):
            normalize_weights({})
        
        with self.assertRaises(ValueError):
            normalize_weights({'a': 0, 'b': 0})
    
    def test_redistribution(self):
        """Test that weights are redistributed proportionally"""
        weights = {'a': 0.3, 'b': 0.6}
        result = normalize_weights(weights)
        # 0.3/(0.3+0.6) = 0.3333..., 0.6/0.9 = 0.6666...
        self.assertAlmostEqual(result['a'], 1/3, places=4)
        self.assertAlmostEqual(result['b'], 2/3, places=4)


class AllocationCalculationTests(TestCase):
    """Test allocation calculation logic"""
    
    def test_fd_only_allocation(self):
        """Test allocation with only FD selected"""
        profile = {
            'lump_sum': 100000,
            'tenure_years': 10,
            'risk_level': 'safe'
        }
        selections = {
            'top_choices': ['fd'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto',
            'mf_choices': [],
            'stock_choices': []
        }
        
        result = calculate_allocation(profile, selections)
        
        # Should have only FD in final weights
        self.assertIn('fd', result['final_weights'])
        self.assertAlmostEqual(result['final_weights']['fd'], 1.0, places=4)
        
        # Amount should equal lump sum
        self.assertAlmostEqual(result['amounts']['fd'], 100000, places=2)
        
        # Should have projections
        self.assertIn('fd', result['projections'])
        self.assertIn('future_value', result['projections']['fd'])
    
    def test_mf_auto_mode(self):
        """Test MF allocation in auto mode"""
        profile = {
            'lump_sum': 100000,
            'tenure_years': 5,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': ['mf'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto',
            'mf_choices': [],
            'stock_choices': []
        }
        
        result = calculate_allocation(profile, selections)
        
        # Should have MF sub-categories
        mf_assets = [k for k in result['final_weights'].keys() if k.startswith('mf_')]
        self.assertGreater(len(mf_assets), 0, "Should have MF sub-assets")
        
        # Weights should sum to 1.0
        total_weight = sum(result['final_weights'].values())
        self.assertAlmostEqual(total_weight, 1.0, places=4)
        
        # Amounts should sum to lump sum (approximately)
        total_amount = sum(result['amounts'].values())
        self.assertAlmostEqual(total_amount, 100000, places=0)
    
    def test_mf_manual_mode(self):
        """Test MF allocation in manual mode with specific selections"""
        profile = {
            'lump_sum': 100000,
            'tenure_years': 5,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': ['mf'],
            'mf_mode': 'manual',
            'stocks_mode': 'auto',
            'mf_choices': ['mf_large', 'mf_flexi'],
            'stock_choices': []
        }
        
        result = calculate_allocation(profile, selections)
        
        # Should only have selected MF types
        self.assertIn('mf_large', result['final_weights'])
        self.assertIn('mf_flexi', result['final_weights'])
        
        # Should not have unselected types
        self.assertNotIn('mf_mid', result['final_weights'])
        self.assertNotIn('mf_small', result['final_weights'])
        
        # Weights should sum to 1.0
        total_weight = sum(result['final_weights'].values())
        self.assertAlmostEqual(total_weight, 1.0, places=4)
    
    def test_stocks_manual_empty_fallback(self):
        """Test that empty manual selection falls back to auto"""
        profile = {
            'lump_sum': 100000,
            'tenure_years': 5,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': ['stocks'],
            'mf_mode': 'auto',
            'stocks_mode': 'manual',
            'mf_choices': [],
            'stock_choices': []  # Manual mode but no choices
        }
        
        result = calculate_allocation(profile, selections)
        
        # Should fall back to auto and have stock assets
        stock_assets = [k for k in result['final_weights'].keys() if k.startswith('stock_')]
        self.assertGreater(len(stock_assets), 0, "Should fall back to auto and have stock assets")
    
    def test_multi_asset_allocation(self):
        """Test allocation with multiple top-level assets"""
        profile = {
            'lump_sum': 100000,
            'tenure_years': 10,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': ['fd', 'mf', 'gold'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto',
            'mf_choices': [],
            'stock_choices': []
        }
        
        result = calculate_allocation(profile, selections)
        
        # Should have FD and Gold as top-level
        self.assertIn('fd', result['final_weights'])
        self.assertIn('gold', result['final_weights'])
        
        # Should have MF sub-categories
        mf_assets = [k for k in result['final_weights'].keys() if k.startswith('mf_')]
        self.assertGreater(len(mf_assets), 0)
        
        # Total weight should be 1.0
        total_weight = sum(result['final_weights'].values())
        self.assertAlmostEqual(total_weight, 1.0, places=3)
        
        # Total amounts should approximately equal lump sum
        total_amount = sum(result['amounts'].values())
        self.assertAlmostEqual(total_amount, 100000, places=0)
    
    def test_projection_math(self):
        """Test that projection calculations are correct"""
        profile = {
            'lump_sum': 100000,
            'tenure_years': 10,
            'risk_level': 'safe'
        }
        selections = {
            'top_choices': ['fd'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto',
            'mf_choices': [],
            'stock_choices': []
        }
        
        result = calculate_allocation(profile, selections)
        
        # FD return is 7.5% per year
        fd_return = ASSET_RETURNS['fd'] / 100
        expected_future = 100000 * ((1 + fd_return) ** 10)
        
        actual_future = result['projections']['fd']['future_value']
        
        # Should be approximately equal (within 1% due to rounding)
        self.assertAlmostEqual(actual_future, expected_future, delta=expected_future * 0.01)
    
    def test_totals_calculation(self):
        """Test that totals are calculated correctly"""
        profile = {
            'lump_sum': 100000,
            'tenure_years': 5,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': ['fd', 'gold'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto',
            'mf_choices': [],
            'stock_choices': []
        }
        
        result = calculate_allocation(profile, selections)
        
        # Sum of projected futures should equal totals.total_future
        sum_futures = sum(
            proj['future_value'] 
            for proj in result['projections'].values()
        )
        self.assertAlmostEqual(
            sum_futures,
            result['totals']['total_future'],
            places=0
        )
        
        # Effective return should be positive
        self.assertGreater(result['totals']['effective_return_pct'], 0)
    
    def test_no_top_choices_raises_error(self):
        """Test that error is raised when no categories selected"""
        profile = {
            'lump_sum': 100000,
            'tenure_years': 5,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': [],
            'mf_mode': 'auto',
            'stocks_mode': 'auto',
            'mf_choices': [],
            'stock_choices': []
        }
        
        with self.assertRaises(ValueError) as context:
            calculate_allocation(profile, selections)
        
        self.assertIn('No investment categories', str(context.exception))
    
    def test_zero_lump_sum_raises_error(self):
        """Test that error is raised for zero lump sum"""
        profile = {
            'lump_sum': 0,
            'tenure_years': 5,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': ['fd'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto',
            'mf_choices': [],
            'stock_choices': []
        }
        
        with self.assertRaises(ValueError) as context:
            calculate_allocation(profile, selections)
        
        self.assertIn('positive', str(context.exception).lower())


class EdgeCaseTests(TestCase):
    """Test edge cases and boundary conditions"""
    
    def test_very_small_amount(self):
        """Test allocation with very small lump sum"""
        profile = {
            'lump_sum': 1000,  # Minimum amount
            'tenure_years': 1,
            'risk_level': 'safe'
        }
        selections = {
            'top_choices': ['fd'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto',
            'mf_choices': [],
            'stock_choices': []
        }
        
        result = calculate_allocation(profile, selections)
        
        # Should complete without error
        self.assertIn('fd', result['amounts'])
        self.assertAlmostEqual(result['amounts']['fd'], 1000, places=2)
    
    def test_long_tenure(self):
        """Test allocation with long tenure (50 years)"""
        profile = {
            'lump_sum': 100000,
            'tenure_years': 50,
            'risk_level': 'aggressive'
        }
        selections = {
            'top_choices': ['stocks'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto',
            'mf_choices': [],
            'stock_choices': []
        }
        
        result = calculate_allocation(profile, selections)
        
        # Future value should be significantly higher
        self.assertGreater(result['totals']['total_future'], 100000 * 5)
    
    def test_all_categories_selected(self):
        """Test allocation with all categories selected"""
        profile = {
            'lump_sum': 1000000,
            'tenure_years': 10,
            'risk_level': 'moderate'
        }
        selections = {
            'top_choices': ['fd', 'mf', 'stocks', 'gold', 'silver', 'swp'],
            'mf_mode': 'auto',
            'stocks_mode': 'auto',
            'mf_choices': [],
            'stock_choices': []
        }
        
        result = calculate_allocation(profile, selections)
        
        # Should have all top-level and nested assets
        self.assertIn('fd', result['final_weights'])
        self.assertIn('gold', result['final_weights'])
        self.assertIn('silver', result['final_weights'])
        self.assertIn('swp', result['final_weights'])
        
        # Should have MF and stock sub-categories
        mf_count = len([k for k in result['final_weights'] if k.startswith('mf_')])
        stock_count = len([k for k in result['final_weights'] if k.startswith('stock_')])
        
        self.assertGreater(mf_count, 0)
        self.assertGreater(stock_count, 0)
        
        # Total should still be normalized
        total_weight = sum(result['final_weights'].values())
        self.assertAlmostEqual(total_weight, 1.0, places=3)
