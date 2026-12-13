from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('onboarding/', views.onboarding_view, name='onboarding'),
    path('onboarding/preview/', views.allocation_preview_ajax, name='onboarding_preview'),
    path('plans/<int:plan_id>/', views.view_plan, name='view_plan'),
    path('plans/<int:plan_id>/delete/', views.delete_plan, name='delete_plan'),
]
