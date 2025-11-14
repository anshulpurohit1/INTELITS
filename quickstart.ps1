# Quick Start Script for IT Support System
# Run this from the ITSS directory: .\quickstart.ps1

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "IT Support System - Quick Start" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python not found! Please install Python 3.10+" -ForegroundColor Red
    exit 1
}

# Check Node.js
Write-Host "Checking Node.js..." -ForegroundColor Yellow
$nodeVersion = node --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Node.js not found! Please install Node.js 18+" -ForegroundColor Red
    exit 1
}

# Check PostgreSQL
Write-Host "Checking PostgreSQL..." -ForegroundColor Yellow
$pgVersion = psql --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ PostgreSQL found: $pgVersion" -ForegroundColor Green
} else {
    Write-Host "⚠ PostgreSQL not found in PATH. Make sure it's installed!" -ForegroundColor Yellow
}

# Check Redis
Write-Host "Checking Redis..." -ForegroundColor Yellow
$redisCheck = Get-Service -Name Redis* -ErrorAction SilentlyContinue
if ($redisCheck) {
    Write-Host "✓ Redis service found" -ForegroundColor Green
} else {
    Write-Host "⚠ Redis not found. Install Redis or run redis-server manually" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Backend Setup" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan

# Backend setup
Set-Location backend

# Check if venv exists
if (-Not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

Write-Host "Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1

Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt --quiet

# Check if .env exists
if (-Not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "⚠ IMPORTANT: Edit backend/.env and add your settings!" -ForegroundColor Red
    Write-Host "   Required: ANTHROPIC_API_KEY, database credentials" -ForegroundColor Red
    Write-Host ""
    $continue = Read-Host "Press Enter after editing .env file, or type 'skip' to continue anyway"
    if ($continue -ne "skip") {
        Write-Host "Please edit backend/.env and run this script again" -ForegroundColor Yellow
        Set-Location ..
        exit 0
    }
}

Write-Host "Running database migrations..." -ForegroundColor Yellow
python manage.py makemigrations
python manage.py migrate

# Check if superuser exists
$superuserCheck = python manage.py shell -c "from django.contrib.auth import get_user_model; print(get_user_model().objects.filter(is_superuser=True).exists())" 2>&1
if ($superuserCheck -notcontains "True") {
    Write-Host ""
    Write-Host "Creating superuser..." -ForegroundColor Yellow
    python manage.py createsuperuser
}

Set-Location ..

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Frontend Setup" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan

Set-Location frontend

# Check if node_modules exists
if (-Not (Test-Path "node_modules")) {
    Write-Host "Installing Node.js dependencies..." -ForegroundColor Yellow
    npm install --legacy-peer-deps
}

# Check if .env exists
if (-Not (Test-Path ".env")) {
    Write-Host "Creating frontend .env file..." -ForegroundColor Yellow
    Copy-Item .env.example .env
}

Set-Location ..

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Setup Complete! 🎉" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "To start the system, open 4 terminals:" -ForegroundColor Yellow
Write-Host ""
Write-Host "Terminal 1 - Django Server:" -ForegroundColor Cyan
Write-Host "  cd backend" -ForegroundColor White
Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "  python manage.py runserver" -ForegroundColor White
Write-Host ""
Write-Host "Terminal 2 - Celery Worker:" -ForegroundColor Cyan
Write-Host "  cd backend" -ForegroundColor White
Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "  celery -A config worker -l info --pool=solo" -ForegroundColor White
Write-Host ""
Write-Host "Terminal 3 - Celery Beat:" -ForegroundColor Cyan
Write-Host "  cd backend" -ForegroundColor White
Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "  celery -A config beat -l info" -ForegroundColor White
Write-Host ""
Write-Host "Terminal 4 - Frontend:" -ForegroundColor Cyan
Write-Host "  cd frontend" -ForegroundColor White
Write-Host "  npm run dev" -ForegroundColor White
Write-Host ""
Write-Host "Access the application:" -ForegroundColor Yellow
Write-Host "  Backend API:  http://localhost:8000" -ForegroundColor White
Write-Host "  Admin Panel:  http://localhost:8000/admin" -ForegroundColor White
Write-Host "  API Docs:     http://localhost:8000/api/docs/" -ForegroundColor White
Write-Host "  Frontend:     http://localhost:3000" -ForegroundColor White
Write-Host ""
Write-Host "📖 Read SETUP.md for detailed instructions" -ForegroundColor Cyan
Write-Host "📝 Check TODO.md for remaining tasks" -ForegroundColor Cyan
Write-Host "📊 See PROJECT_SUMMARY.md for complete overview" -ForegroundColor Cyan
Write-Host ""
