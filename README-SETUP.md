# MoneyMorph - Local Development Setup

## Quick Start

### Prerequisites
- Python 3.10 or 3.11 (or system default if newer)
- pip
- git

### Initial Setup

1. **Clone or navigate to the project directory:**
   ```bash
   cd c:\Code\project\MoneyMorph\project
   ```

2. **Create and activate virtual environment:**
   
   **Unix/macOS/Linux:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   
   **Windows PowerShell:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   
   **Windows Command Prompt:**
   ```cmd
   python -m venv venv
   venv\Scripts\activate.bat
   ```

3. **Upgrade pip and install dependencies:**
   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
   
   If `requirements.txt` doesn't exist yet, install manually:
   ```bash
   pip install Django==4.2.16 python-dotenv==1.0.0 django-crispy-forms==2.0 crispy-bootstrap4==2.0.0 django-widget-tweaks==1.5.0 whitenoise==6.6.0
   ```

4. **Create `.env` file from template:**
   ```bash
   # Unix/macOS/Linux
   cp .env.example .env
   
   # Windows PowerShell
   Copy-Item .env.example .env
   
   # Windows Command Prompt
   copy .env.example .env
   ```

5. **Generate and set SECRET_KEY:**
   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```
   Copy the output and paste it into `.env` as `DJANGO_SECRET_KEY=<your-key-here>`

6. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

7. **Create superuser (admin account):**
   ```bash
   python manage.py createsuperuser
   ```

8. **Run the development server:**
   ```bash
   python manage.py runserver
   ```
   
   Visit: http://127.0.0.1:8000/
   Admin: http://127.0.0.1:8000/admin/

### Daily Development Workflow

1. **Activate virtual environment** (if not already active)
2. **Run server:** `python manage.py runserver`
3. **Run migrations** (if models changed): `python manage.py makemigrations && python manage.py migrate`

### Before Pushing to GitHub

**IMPORTANT:** Never commit sensitive data or large files!

#### What NOT to commit:
- `venv/` folder (virtual environment)
- `.env` file (contains secrets)
- `db.sqlite3` (database with personal data)
- `__pycache__/` folders
- IDE-specific files (`.vscode/`, `.idea/`)

#### What TO commit:
- `.env.example` (template without secrets)
- `.gitignore` (protection rules)
- `requirements.txt` (dependency list)
- Source code files
- `README-SETUP.md` (this file)

#### Remove accidentally committed files:

```bash
# Remove venv from git (if accidentally committed)
git rm -r --cached venv/

# Remove .env from git (if accidentally committed)
git rm --cached .env

# Remove database from git (if accidentally committed)
git rm --cached db.sqlite3

# Add .gitignore and commit the removal
git add .gitignore
git commit -m "Remove sensitive files and add .gitignore"
```

#### Clean commit workflow:

```bash
# Check what will be committed
git status

# Add only the files you want
git add .

# Verify .gitignore is working
git status  # Should NOT show venv/, .env, db.sqlite3

# Commit and push
git commit -m "Initial project setup"
git push origin main
```

### Regenerating requirements.txt

After installing new packages:
```bash
pip freeze > requirements.txt
```

### Optional Dev Tools

```bash
# Code formatting with Black
black .

# Linting with flake8
flake8 .

# Run tests with pytest
pytest
```

### Chart.js CDN Integration

Add this to your HTML template `<head>` section:
```html
<!-- Chart.js CDN -->
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
```

Example usage in template:
```html
<canvas id="myChart" width="400" height="200"></canvas>
<script>
    const ctx = document.getElementById('myChart').getContext('2d');
    const myChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['January', 'February', 'March', 'April', 'May'],
            datasets: [{
                label: 'Revenue',
                data: [12, 19, 3, 5, 2],
                backgroundColor: 'rgba(75, 192, 192, 0.2)',
                borderColor: 'rgba(75, 192, 192, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
</script>
```

### Troubleshooting

**Issue:** `Activate.ps1` cannot be loaded (Windows PowerShell)
**Solution:** Run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

**Issue:** Module not found errors
**Solution:** Make sure virtual environment is activated and run `pip install -r requirements.txt`

**Issue:** SECRET_KEY error
**Solution:** Ensure `.env` file exists with valid `DJANGO_SECRET_KEY` value

---

## Project Structure

```
MoneyMorph/
├── venv/                  # Virtual environment (DO NOT COMMIT)
├── moneymorph/            # Django project folder
│   ├── __init__.py
│   ├── settings.py        # Main settings (load from .env)
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── core/                  # Core app
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   └── views.py
├── manage.py
├── .env                   # Environment variables (DO NOT COMMIT)
├── .env.example           # Template (COMMIT THIS)
├── .gitignore             # Git ignore rules (COMMIT THIS)
├── requirements.txt       # Python dependencies (COMMIT THIS)
└── README-SETUP.md        # This file (COMMIT THIS)
```
