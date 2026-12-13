"""
Utility functions for MoneyMorph Investment Allocation

Handles weight normalization and allocation calculations based on
risk profiles, asset selection, and return projections.
"""

from decimal import Decimal
from typing import Dict, List
from .constants import (
    RISK_PROFILES,
    ASSET_RETURNS,
    AUTO_SUB_WEIGHTS,
    DEFAULT_INFLATION
)


def normalize_weights(weights_dict: Dict[str, float]) -> Dict[str, float]:
    """
    Normalize weight dictionary to sum to 1.0.
    
    Removes zero/negative weights and redistributes remaining weights
    proportionally to sum to exactly 1.0.
    
    Args:
        weights_dict: Dictionary of {asset: weight}
    
    Returns:
        Normalized dictionary where sum of weights = 1.0
    
    Example:
        >>> normalize_weights({'a': 0.6, 'b': 0.3, 'c': 0.0})
        {'a': 0.6666..., 'b': 0.3333...}
    """
    # Remove zero or negative weights
    filtered = {k: v for k, v in weights_dict.items() if v > 0}
    
    if not filtered:
        raise ValueError("No positive weights to normalize")
    
    total = sum(filtered.values())
    
    if total == 0:
        raise ValueError("Sum of weights is zero")
    
    # Normalize to sum=1.0
    normalized = {k: v / total for k, v in filtered.items()}
    
    return normalized


def calculate_allocation(profile_dict: Dict, selections_dict: Dict) -> Dict:
    """
    Calculate investment allocation based on profile and selections.
    
    Args:
        profile_dict: User profile containing:
            - lump_sum (Decimal): Total investment amount
            - tenure_years (int): Investment duration
            - risk_level (str): 'safe', 'moderate', or 'aggressive'
            - age, other_income_total, monthly_allowance, monthly_needs (optional)
        
        selections_dict: User selections containing:
            - top_choices (list): Selected top-level assets
            - mf_mode (str): 'auto' or 'manual'
            - mf_choices (list): Selected MF sub-categories (if manual)
            - stocks_mode (str): 'auto' or 'manual'
            - stock_choices (list): Selected stock sub-categories (if manual)
    
    Returns:
        Dictionary containing:
            - final_weights: {asset: weight} for all selected assets
            - amounts: {asset: allocated_amount} in rupees
            - projections: {asset: {future_value, real_value}}
            - totals: {total_future, total_real, effective_return_pct}
    
    Raises:
        ValueError: If no top choices selected or invalid data
    """
    # Extract profile data
    lump_sum = float(profile_dict.get('lump_sum', 0))
    tenure = int(profile_dict.get('tenure_years', 1))
    risk_level = profile_dict.get('risk_level', 'moderate')
    
    # Extract selections
    top_choices = selections_dict.get('top_choices', [])
    
    if not top_choices:
        raise ValueError("No investment categories selected")
    
    if lump_sum <= 0:
        raise ValueError("Lump sum must be positive")
    
    # Step 1: Get base weights from risk profile
    base_weights = RISK_PROFILES.get(risk_level, RISK_PROFILES['moderate']).copy()
    
    # Step 2: Filter to only selected top-level choices
    filtered_weights = {k: v for k, v in base_weights.items() if k in top_choices}
    
    if not filtered_weights:
        raise ValueError("Selected categories not found in risk profile")
    
    # Step 3: Normalize top-level weights
    top_level_weights = normalize_weights(filtered_weights)
    
    # Step 4: Expand nested categories (MF and Stocks)
    final_weights = {}
    
    for asset, weight in top_level_weights.items():
        if asset == 'mf' and 'mf' in top_choices:
            # Handle Mutual Funds sub-allocation
            sub_weights = _get_sub_allocation(
                'mf',
                selections_dict.get('mf_mode', 'auto'),
                selections_dict.get('mf_choices', []),
                risk_level
            )
            # Multiply parent weight by sub-weights
            for sub_asset, sub_weight in sub_weights.items():
                final_weights[sub_asset] = weight * sub_weight
        
        elif asset == 'stocks' and 'stocks' in top_choices:
            # Handle Stocks sub-allocation
            sub_weights = _get_sub_allocation(
                'stocks',
                selections_dict.get('stocks_mode', 'auto'),
                selections_dict.get('stock_choices', []),
                risk_level
            )
            # Multiply parent weight by sub-weights
            for sub_asset, sub_weight in sub_weights.items():
                final_weights[sub_asset] = weight * sub_weight
        
        else:
            # Simple asset (FD, Gold, Silver, SWP)
            final_weights[asset] = weight
    
    # Step 5: Calculate amounts
    amounts = {
        asset: round(lump_sum * weight, 2)
        for asset, weight in final_weights.items()
    }
    
    # Step 6: Calculate projections
    projections = {}
    total_future = 0
    total_real = 0
    
    for asset, amount in amounts.items():
        # Get return rate for this asset
        return_rate = ASSET_RETURNS.get(asset, 8.0) / 100  # Convert to decimal
        
        # Future value: FV = PV * (1 + r)^n
        future_value = amount * ((1 + return_rate) ** tenure)
        
        # Real value (inflation-adjusted): RV = FV / (1 + i)^n
        real_value = future_value / ((1 + DEFAULT_INFLATION) ** tenure)
        
        projections[asset] = {
            'future_value': round(future_value, 2),
            'real_value': round(real_value, 2),
            'return_rate': ASSET_RETURNS.get(asset, 8.0)
        }
        
        total_future += future_value
        total_real += real_value
    
    # Step 7: Calculate effective return
    # Effective return: ((FV / PV) ^ (1/n)) - 1
    if lump_sum > 0 and tenure > 0:
        effective_return = ((total_future / lump_sum) ** (1 / tenure)) - 1
        effective_return_pct = round(effective_return * 100, 2)
    else:
        effective_return_pct = 0.0
    
    # Compile results
    result = {
        'final_weights': {k: round(v, 4) for k, v in final_weights.items()},
        'amounts': amounts,
        'projections': projections,
        'totals': {
            'invested': round(lump_sum, 2),
            'total_future': round(total_future, 2),
            'total_real': round(total_real, 2),
            'effective_return_pct': effective_return_pct,
            'tenure_years': tenure
        }
    }
    
    return result


def _get_sub_allocation(
    parent: str,
    mode: str,
    manual_choices: List[str],
    risk_level: str
) -> Dict[str, float]:
    """
    Get sub-asset allocation weights for MF or Stocks.
    
    Args:
        parent: 'mf' or 'stocks'
        mode: 'auto' or 'manual'
        manual_choices: List of selected sub-assets (if manual)
        risk_level: User's risk profile
    
    Returns:
        Normalized weights dict for sub-assets
    """
    if mode == 'auto':
        # Use predefined auto weights for this risk level
        auto_weights = AUTO_SUB_WEIGHTS.get(risk_level, {}).get(parent, {})
        if auto_weights:
            return auto_weights
        else:
            # Fallback: distribute equally among default options
            if parent == 'mf':
                defaults = ['mf_large', 'mf_flexi', 'mf_mid']
            else:  # stocks
                defaults = ['stock_blue', 'stock_large', 'stock_mid']
            return {asset: 1.0 / len(defaults) for asset in defaults}
    
    else:  # manual mode
        if not manual_choices:
            # No manual choices: fallback to auto
            return _get_sub_allocation(parent, 'auto', [], risk_level)
        
        # Use return rates to create relative weights
        sub_weights = {}
        for asset in manual_choices:
            return_rate = ASSET_RETURNS.get(asset, 10.0)
            sub_weights[asset] = return_rate
        
        # Normalize to sum=1.0
        return normalize_weights(sub_weights)


def format_currency(amount: float) -> str:
    """
    Format number as Indian currency string.
    
    Args:
        amount: Numeric amount
    
    Returns:
        Formatted string like "₹1,23,456.78"
    """
    return f"₹{amount:,.2f}"


def get_asset_display_name(asset_code: str) -> str:
    """
    Get human-readable name for asset code.
    
    Args:
        asset_code: Asset identifier like 'mf_large', 'stock_blue', 'fd'
    
    Returns:
        Display name like "Large Cap MF", "Blue Chip Stocks", "Fixed Deposit"
    """
    names = {
        'fd': 'Fixed Deposit',
        'gold': 'Gold',
        'silver': 'Silver',
        'swp': 'SWP',
        'mf_large': 'Large Cap MF',
        'mf_flexi': 'Flexi Cap MF',
        'mf_mid': 'Mid Cap MF',
        'mf_small': 'Small Cap MF',
        'mf_gold': 'Gold ETF',
        'mf_govt': 'Government Bonds',
        'mf_swp': 'SWP-based MF',
        'stock_blue': 'Blue Chip Stocks',
        'stock_large': 'Large Cap Stocks',
        'stock_mid': 'Mid Cap Stocks',
        'stock_small': 'Small Cap Stocks',
        'stock_penny': 'Penny Stocks'
    }
    return names.get(asset_code, asset_code.replace('_', ' ').title())
