#!/bin/bash

# MoneyMorph Project Setup Script (Bash)
# This script creates the virtual environment, installs dependencies,
# and sets up the Django project for local development.

set -e  # Exit on error

echo "=========================================="
echo "MoneyMorph Project Setup Script"
echo "=========================================="
echo ""

# Step 1: Create virtual environment
if [ -d "venv" ]; then
    echo "✓ Virtual environment 'venv' already exists. Skipping creation."
else
    echo "Creating virtual environment 'venv'..."
    python3 -m venv venv
    echo "✓ Virtual environment created."
fi
echo ""

# Step 2: Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated."
echo ""

# Step 3: Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip
echo "✓ pip upgraded."
echo ""

# Step 4: Install dependencies
echo "Installing Python packages..."
pip install Django==4.2.16 python-dotenv==1.0.0
pip install django-crispy-forms==2.0 crispy-bootstrap4==2.0.0
pip install django-widget-tweaks==1.5.0 whitenoise==6.6.0

# Optional dev tools
read -p "Install optional dev tools (black, flake8, pytest-django)? [y/N] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    pip install black==23.12.1 flake8==6.1.0 pytest-django==4.7.0
    echo "✓ Dev tools installed."
fi
echo "✓ All packages installed."
echo ""

# Step 5: Create requirements.txt
echo "Generating requirements.txt..."
pip freeze > requirements.txt
echo "✓ requirements.txt created."
echo ""

# Step 6: Create Django project and app
if [ -f "manage.py" ]; then
    echo "✓ Django project already exists. Skipping project creation."
else
    echo "Creating Django project 'moneymorph'..."
    django-admin startproject moneymorph .
    echo "✓ Django project created."
fi

if [ -d "core" ]; then
    echo "✓ App 'core' already exists. Skipping app creation."
else
    echo "Creating Django app 'core'..."
    python manage.py startapp core
    echo "✓ App 'core' created."
fi
echo ""

# Step 7: Create .env file from template
if [ -f ".env" ]; then
    echo "✓ .env file already exists. Skipping creation."
else
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "✓ .env file created from .env.example"
        echo ""
        echo "⚠️  IMPORTANT: Generate a SECRET_KEY and add it to .env"
        echo "Run this command to generate a key:"
        echo "  python -c \"from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())\""
    else
        echo "⚠️  .env.example not found. Create it first."
    fi
fi
echo ""

# Step 8: Run migrations
echo "Running database migrations..."
python manage.py makemigrations
python manage.py migrate
echo "✓ Migrations complete."
echo ""

# Step 9: Create superuser
read -p "Create superuser now? [y/N] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python manage.py createsuperuser
    echo "✓ Superuser created."
fi
echo ""

# Final instructions
echo "=========================================="
echo "✓ Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Generate SECRET_KEY and add it to .env:"
echo "   python -c \"from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())\""
echo ""
echo "2. Start the development server:"
echo "   python manage.py runserver"
echo ""
echo "3. Visit http://127.0.0.1:8000/ in your browser"
echo ""
echo "Remember to activate the virtual environment each time:"
echo "   source venv/bin/activate"
echo ""
