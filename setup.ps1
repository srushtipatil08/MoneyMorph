# MoneyMorph Project Setup Script (PowerShell)
# This script creates the virtual environment, installs dependencies,
# and sets up the Django project for local development.

$ErrorActionPreference = "Stop"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "MoneyMorph Project Setup Script" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Create virtual environment
if (Test-Path "venv") {
    Write-Host "✓ Virtual environment 'venv' already exists. Skipping creation." -ForegroundColor Green
} else {
    Write-Host "Creating virtual environment 'venv'..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✓ Virtual environment created." -ForegroundColor Green
}
Write-Host ""

# Step 2: Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1
Write-Host "✓ Virtual environment activated." -ForegroundColor Green
Write-Host ""

# Step 3: Upgrade pip
Write-Host "Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip
Write-Host "✓ pip upgraded." -ForegroundColor Green
Write-Host ""

# Step 4: Install dependencies
Write-Host "Installing Python packages..." -ForegroundColor Yellow
pip install Django==4.2.16 python-dotenv==1.0.0
pip install django-crispy-forms==2.0 crispy-bootstrap4==2.0.0
pip install django-widget-tweaks==1.5.0 whitenoise==6.6.0

# Optional dev tools
$installDevTools = Read-Host "Install optional dev tools (black, flake8, pytest-django)? [y/N]"
if ($installDevTools -eq "y" -or $installDevTools -eq "Y") {
    pip install black==23.12.1 flake8==6.1.0 pytest-django==4.7.0
    Write-Host "✓ Dev tools installed." -ForegroundColor Green
}
Write-Host "✓ All packages installed." -ForegroundColor Green
Write-Host ""

# Step 5: Create requirements.txt
Write-Host "Generating requirements.txt..." -ForegroundColor Yellow
pip freeze > requirements.txt
Write-Host "✓ requirements.txt created." -ForegroundColor Green
Write-Host ""

# Step 6: Create Django project and app
if (Test-Path "manage.py") {
    Write-Host "✓ Django project already exists. Skipping project creation." -ForegroundColor Green
} else {
    Write-Host "Creating Django project 'moneymorph'..." -ForegroundColor Yellow
    django-admin startproject moneymorph .
    Write-Host "✓ Django project created." -ForegroundColor Green
}

if (Test-Path "core") {
    Write-Host "✓ App 'core' already exists. Skipping app creation." -ForegroundColor Green
} else {
    Write-Host "Creating Django app 'core'..." -ForegroundColor Yellow
    python manage.py startapp core
    Write-Host "✓ App 'core' created." -ForegroundColor Green
}
Write-Host ""

# Step 7: Create .env file from template
if (Test-Path ".env") {
    Write-Host "✓ .env file already exists. Skipping creation." -ForegroundColor Green
} else {
    if (Test-Path ".env.example") {
        Copy-Item .env.example .env
        Write-Host "✓ .env file created from .env.example" -ForegroundColor Green
        Write-Host ""
        Write-Host "⚠️  IMPORTANT: Generate a SECRET_KEY and add it to .env" -ForegroundColor Yellow
        Write-Host "Run this command to generate a key:" -ForegroundColor Yellow
        Write-Host "  python -c `"from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())`"" -ForegroundColor Cyan
    } else {
        Write-Host "⚠️  .env.example not found. Create it first." -ForegroundColor Yellow
    }
}
Write-Host ""

# Step 8: Run migrations
Write-Host "Running database migrations..." -ForegroundColor Yellow
python manage.py makemigrations
python manage.py migrate
Write-Host "✓ Migrations complete." -ForegroundColor Green
Write-Host ""

# Step 9: Create superuser
$createSuperuser = Read-Host "Create superuser now? [y/N]"
if ($createSuperuser -eq "y" -or $createSuperuser -eq "Y") {
    python manage.py createsuperuser
    Write-Host "✓ Superuser created." -ForegroundColor Green
}
Write-Host ""

# Final instructions
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✓ Setup Complete!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Generate SECRET_KEY and add it to .env:"
Write-Host "   python -c `"from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())`"" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Start the development server:"
Write-Host "   python manage.py runserver" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. Visit http://127.0.0.1:8000/ in your browser"
Write-Host ""
Write-Host "Remember to activate the virtual environment each time:"
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host ""
