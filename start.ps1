# Start All Services Script
# Run this after initial setup: .\start.ps1

Write-Host "Starting IT Support System..." -ForegroundColor Cyan
Write-Host ""

# Check if setup is complete
if (-Not (Test-Path "backend/venv")) {
    Write-Host "⚠ Backend not set up. Run .\quickstart.ps1 first" -ForegroundColor Red
    exit 1
}

if (-Not (Test-Path "frontend/node_modules")) {
    Write-Host "⚠ Frontend not set up. Run .\quickstart.ps1 first" -ForegroundColor Red
    exit 1
}

Write-Host "Starting services in new windows..." -ForegroundColor Yellow
Write-Host ""

# Start Django
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\backend'; .\venv\Scripts\Activate.ps1; Write-Host 'Django Server Starting...' -ForegroundColor Green; python manage.py runserver"

# Wait a bit
Start-Sleep -Seconds 2

# Start Celery Worker
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\backend'; .\venv\Scripts\Activate.ps1; Write-Host 'Celery Worker Starting...' -ForegroundColor Green; celery -A config worker -l info --pool=solo"

# Start Celery Beat
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\backend'; .\venv\Scripts\Activate.ps1; Write-Host 'Celery Beat Starting...' -ForegroundColor Green; celery -A config beat -l info"

# Start Frontend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\frontend'; Write-Host 'Frontend Starting...' -ForegroundColor Green; npm run dev"

Write-Host "✓ All services started in separate windows!" -ForegroundColor Green
Write-Host ""
Write-Host "Wait a few seconds, then access:" -ForegroundColor Yellow
Write-Host "  Backend API:  http://localhost:8000" -ForegroundColor White
Write-Host "  Admin Panel:  http://localhost:8000/admin" -ForegroundColor White
Write-Host "  API Docs:     http://localhost:8000/api/docs/" -ForegroundColor White
Write-Host "  Frontend:     http://localhost:3000" -ForegroundColor White
Write-Host ""
Write-Host "To stop all services, close the terminal windows" -ForegroundColor Cyan
