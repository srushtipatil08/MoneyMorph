from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import json

from .forms import OnboardingForm
from .models import InvestmentPlan
from .utils import calculate_allocation, get_asset_display_name, format_currency


def register_view(request):
    """
    User registration view.
    Creates a new user account and redirects to login page.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created successfully for {username}! You can now log in.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserCreationForm()
    
    return render(request, 'register.html', {'form': form})


def login_view(request):
    """
    User login view.
    Authenticates user and redirects to dashboard.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    """
    User logout view.
    Logs out user and redirects to login page.
    """
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required
def dashboard_view(request):
    """
    Dashboard view - only accessible to logged-in users.
    Shows user's saved investment plans.
    """
    # Get all plans for the current user, ordered by most recent first
    saved_plans = InvestmentPlan.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'user': request.user,
        'saved_plans': saved_plans,
        'total_plans': saved_plans.count()
    }
    return render(request, 'dashboard.html', context)


def onboarding_view(request):
    """
    Investment onboarding form view.
    
    Handles both GET (display form) and POST (process and save/preview).
    Supports AJAX preview without page reload.
    Always shows a clean form - no auto-prefill.
    """
    if request.method == 'POST':
        form = OnboardingForm(request.POST)
        
        if form.is_valid():
            # Build profile and selections dicts
            profile_dict = {
                'age': form.cleaned_data['age'],
                'lump_sum': float(form.cleaned_data['lump_sum']),
                'tenure_years': form.cleaned_data['tenure_years'],
                'risk_level': form.cleaned_data['risk_level'],
                'other_income_total': float(form.cleaned_data.get('other_income_total') or 0),
                'monthly_allowance': float(form.cleaned_data.get('monthly_allowance') or 0),
                'monthly_needs': float(form.cleaned_data.get('monthly_needs') or 0)
            }
            
            selections_dict = {
                'top_choices': form.cleaned_data['top_choices'],
                'mf_mode': form.cleaned_data.get('mf_mode', 'auto'),
                'mf_choices': form.cleaned_data.get('mf_choices', []),
                'stocks_mode': form.cleaned_data.get('stocks_mode', 'auto'),
                'stock_choices': form.cleaned_data.get('stock_choices', [])
            }
            
            try:
                # Calculate allocation
                allocation_result = calculate_allocation(profile_dict, selections_dict)
                
                # Determine action: preview or save
                action = request.POST.get('action', 'preview')
                
                if action == 'save':
                    # Get plan name or generate one
                    plan_name = form.cleaned_data.get('plan_name')
                    if not plan_name:
                        from datetime import datetime
                        plan_name = f"Investment Plan - {datetime.now().strftime('%b %d, %Y %I:%M %p')}"
                    
                    # Save to database
                    plan = InvestmentPlan(
                        user=request.user if request.user.is_authenticated else None,
                        profile=profile_dict,
                        selections=selections_dict,
                        allocation=allocation_result['amounts'],
                        projections=allocation_result['projections']
                    )
                    plan.save()
                    
                    if request.user.is_authenticated:
                        messages.success(request, f'Investment plan "{plan_name}" saved successfully!')
                        return redirect('dashboard')
                    else:
                        # Save to session for guests
                        request.session['draft_plan'] = plan.id
                        messages.info(request, f'Plan "{plan_name}" saved locally in this browser session.')
                
                # For preview (or after save), render with results
                context = {
                    'form': form,
                    'allocation': allocation_result,
                    'profile': profile_dict,
                    'show_results': True
                }
                return render(request, 'onboarding.html', context)
                
            except ValueError as e:
                messages.error(request, f'Allocation error: {str(e)}')
                form.add_error(None, str(e))
        else:
            messages.error(request, 'Please correct the errors below.')
    
    else:
        # GET request - always show clean form
        form = OnboardingForm()
    
    context = {
        'form': form,
        'show_results': False
    }
    return render(request, 'onboarding.html', context)


@require_http_methods(["POST"])
def allocation_preview_ajax(request):
    """
    AJAX endpoint for real-time allocation preview.
    
    Accepts JSON payload with form data and returns allocation results.
    """
    try:
        # Parse JSON data
        data = json.loads(request.body)
        
        # Validate required fields
        required_fields = ['age', 'lump_sum', 'tenure_years', 'risk_level', 'top_choices']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }, status=400)
        
        # Build profile dict
        profile_dict = {
            'age': int(data['age']),
            'lump_sum': float(data['lump_sum']),
            'tenure_years': int(data['tenure_years']),
            'risk_level': data['risk_level'],
            'other_income_total': float(data.get('other_income_total', 0)),
            'monthly_allowance': float(data.get('monthly_allowance', 0)),
            'monthly_needs': float(data.get('monthly_needs', 0))
        }
        
        # Build selections dict
        selections_dict = {
            'top_choices': data['top_choices'],
            'mf_mode': data.get('mf_mode', 'auto'),
            'mf_choices': data.get('mf_choices', []),
            'stocks_mode': data.get('stocks_mode', 'auto'),
            'stock_choices': data.get('stock_choices', [])
        }
        
        # Calculate allocation
        allocation_result = calculate_allocation(profile_dict, selections_dict)
        
        # Format for JSON response
        chart_data = {
            'labels': [get_asset_display_name(asset) for asset in allocation_result['final_weights'].keys()],
            'data': [weight * 100 for weight in allocation_result['final_weights'].values()],
            'backgroundColor': _get_chart_colors(len(allocation_result['final_weights']))
        }
        
        # Format table data
        table_data = []
        for asset, weight in allocation_result['final_weights'].items():
            proj = allocation_result['projections'][asset]
            table_data.append({
                'asset': get_asset_display_name(asset),
                'weight_pct': round(weight * 100, 2),
                'amount': allocation_result['amounts'][asset],
                'future_value': proj['future_value'],
                'real_value': proj['real_value'],
                'return_rate': proj['return_rate']
            })
        
        return JsonResponse({
            'success': True,
            'chart': chart_data,
            'table': table_data,
            'totals': allocation_result['totals']
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON data'
        }, status=400)
    
    except ValueError as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Server error: {str(e)}'
        }, status=500)


def _get_chart_colors(count: int) -> list:
    """Generate color palette for chart"""
    colors = [
        '#4f46e5',  # Primary blue
        '#10b981',  # Green
        '#f59e0b',  # Amber
        '#ef4444',  # Red
        '#8b5cf6',  # Purple
        '#ec4899',  # Pink
        '#06b6d4',  # Cyan
        '#84cc16',  # Lime
        '#f97316',  # Orange
        '#6366f1'   # Indigo
    ]
    # Repeat if more colors needed
    while len(colors) < count:
        colors.extend(colors)
    return colors[:count]


@login_required
def view_plan(request, plan_id):
    """
    View details of a saved investment plan.
    """
    plan = get_object_or_404(InvestmentPlan, id=plan_id, user=request.user)
    return render(request, 'plan_detail.html', {'plan': plan})


@login_required
def delete_plan(request, plan_id):
    """
    Delete a saved investment plan.
    """
    plan = get_object_or_404(InvestmentPlan, id=plan_id, user=request.user)
    
    plan_name = plan.get_profile_summary()
    plan.delete()
    
    messages.success(request, f'Plan "{plan_name}" has been deleted successfully.')
    return redirect('dashboard')
