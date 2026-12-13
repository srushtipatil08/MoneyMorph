from django import template

register = template.Library()


@register.filter(name='get_item')
def get_item(dictionary, key):
    """
    Template filter to access dictionary items by key.
    Usage: {{ my_dict|get_item:key_variable }}
    """
    if dictionary is None:
        return None
    return dictionary.get(key)


@register.filter(name='indian_currency')
def indian_currency(value):
    """
    Format number as Indian currency with commas.
    Usage: {{ amount|indian_currency }}
    Example: 5000000 → ₹50,00,000
    """
    try:
        value = float(value)
        if value < 0:
            sign = '-'
            value = abs(value)
        else:
            sign = ''
        
        # Convert to string
        s = f'{value:.2f}'
        # Split integer and decimal parts
        parts = s.split('.')
        integer_part = parts[0]
        decimal_part = parts[1] if len(parts) > 1 else '00'
        
        # Format integer part with Indian numbering system
        if len(integer_part) <= 3:
            formatted = integer_part
        else:
            # Last 3 digits
            last_three = integer_part[-3:]
            # Remaining digits in groups of 2
            remaining = integer_part[:-3]
            
            # Add commas every 2 digits from right
            groups = []
            while remaining:
                groups.append(remaining[-2:])
                remaining = remaining[:-2]
            
            formatted = ','.join(reversed(groups)) + ',' + last_three
        
        return f'{sign}₹{formatted}.{decimal_part}'
    except (ValueError, TypeError):
        return value

