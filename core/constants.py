"""
Constants for MoneyMorph Investment Allocation System

This module contains risk profiles, asset return rates, and other constants
used in the investment allocation calculations.

NOTE: ASSET_RETURNS values are example placeholders based on typical market averages.
Replace with researched, up-to-date values for production use.
"""

# Risk profile templates - default allocation weights per risk level
RISK_PROFILES = {
    'safe': {
        'fd': 0.60,       # Fixed Deposit - 60%
        'mf': 0.25,       # Mutual Funds - 25%
        'stocks': 0.05,   # Stocks - 5%
        'gold': 0.05,     # Gold - 5%
        'silver': 0.03,   # Silver - 3%
        'swp': 0.02       # Systematic Withdrawal Plan - 2%
    },
    'moderate': {
        'fd': 0.30,       # Fixed Deposit - 30%
        'mf': 0.40,       # Mutual Funds - 40%
        'stocks': 0.20,   # Stocks - 20%
        'gold': 0.05,     # Gold - 5%
        'silver': 0.03,   # Silver - 3%
        'swp': 0.02       # Systematic Withdrawal Plan - 2%
    },
    'aggressive': {
        'fd': 0.10,       # Fixed Deposit - 10%
        'mf': 0.35,       # Mutual Funds - 35%
        'stocks': 0.45,   # Stocks - 45%
        'gold': 0.05,     # Gold - 5%
        'silver': 0.03,   # Silver - 3%
        'swp': 0.02       # Systematic Withdrawal Plan - 2%
    }
}

# Expected annual returns (in percentage) for each asset type
# NOTE: These are example values. Replace with researched averages for your region/timeframe.
ASSET_RETURNS = {
    # Top-level assets
    'fd': 7.5,           # Fixed Deposit
    'gold': 8.0,         # Physical Gold
    'silver': 6.0,       # Physical Silver
    'swp': 9.0,          # Systematic Withdrawal Plan
    
    # Mutual Fund sub-categories
    'mf_large': 11.0,    # Large Cap MF
    'mf_flexi': 12.5,    # Flexi Cap MF
    'mf_mid': 13.0,      # Mid Cap MF
    'mf_small': 14.0,    # Small Cap MF
    'mf_gold': 8.0,      # Gold ETF
    'mf_govt': 6.5,      # Government Bonds
    'mf_swp': 9.0,       # MF-based SWP
    
    # Stock sub-categories
    'stock_blue': 12.0,  # Blue Chip Stocks
    'stock_large': 11.5, # Large Cap Stocks
    'stock_mid': 13.5,   # Mid Cap Stocks
    'stock_small': 15.0, # Small Cap Stocks
    'stock_penny': 20.0  # Penny Stocks (high risk)
}

# Default sub-allocation weights when in AUTO mode
# These define how to split MF and Stocks categories by default
AUTO_SUB_WEIGHTS = {
    'safe': {
        'mf': {
            'mf_large': 0.40,
            'mf_flexi': 0.30,
            'mf_govt': 0.20,
            'mf_gold': 0.10
        },
        'stocks': {
            'stock_blue': 0.60,
            'stock_large': 0.40
        }
    },
    'moderate': {
        'mf': {
            'mf_large': 0.30,
            'mf_flexi': 0.35,
            'mf_mid': 0.20,
            'mf_gold': 0.10,
            'mf_govt': 0.05
        },
        'stocks': {
            'stock_blue': 0.40,
            'stock_large': 0.30,
            'stock_mid': 0.20,
            'stock_small': 0.10
        }
    },
    'aggressive': {
        'mf': {
            'mf_flexi': 0.35,
            'mf_mid': 0.30,
            'mf_small': 0.25,
            'mf_large': 0.10
        },
        'stocks': {
            'stock_large': 0.25,
            'stock_mid': 0.30,
            'stock_small': 0.30,
            'stock_blue': 0.10,
            'stock_penny': 0.05
        }
    }
}

# Default inflation rate for real return calculations
DEFAULT_INFLATION = 0.04  # 4% annual inflation

# Choice options for forms
TOP_LEVEL_CHOICES = [
    ('fd', 'Fixed Deposit'),
    ('mf', 'Mutual Funds'),
    ('stocks', 'Stocks'),
    ('gold', 'Gold'),
    ('silver', 'Silver'),
    ('swp', 'SWP (Systematic Withdrawal Plan)')
]

MF_SUB_CHOICES = [
    ('mf_large', 'Large Cap MF'),
    ('mf_flexi', 'Flexi Cap MF'),
    ('mf_mid', 'Mid Cap MF'),
    ('mf_small', 'Small Cap MF'),
    ('mf_gold', 'Gold ETF'),
    ('mf_govt', 'Government Bonds'),
    ('mf_swp', 'SWP-based MF')
]

STOCK_SUB_CHOICES = [
    ('stock_blue', 'Blue Chip Stocks'),
    ('stock_large', 'Large Cap Stocks'),
    ('stock_mid', 'Mid Cap Stocks'),
    ('stock_small', 'Small Cap Stocks'),
    ('stock_penny', 'Penny Stocks')
]

RISK_LEVEL_CHOICES = [
    ('safe', 'Safe (Conservative)'),
    ('moderate', 'Moderate (Balanced)'),
    ('aggressive', 'Aggressive (Growth-focused)')
]

MODE_CHOICES = [
    ('auto', 'Auto (Recommended)'),
    ('manual', 'Manual (Custom Selection)')
]
