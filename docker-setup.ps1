# 🚀 Quick Start with Docker (Recommended)

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "IT Support System - Docker Setup" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Check Docker
Write-Host "Checking Docker..." -ForegroundColor Yellow
$dockerVersion = docker --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] Docker found: $dockerVersion" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Docker not found! Please install Docker Desktop" -ForegroundColor Red
    Write-Host "  Download from: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

# Check Docker Compose
Write-Host "Checking Docker Compose..." -ForegroundColor Yellow
$composeVersion = docker-compose --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] Docker Compose found: $composeVersion" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Docker Compose not found! It should come with Docker Desktop" -ForegroundColor Red
    exit 1
}

# Check if .env.docker exists
if (-Not (Test-Path ".env.docker")) {
    Write-Host ""
    Write-Host "Creating .env.docker from template..." -ForegroundColor Yellow
    Copy-Item .env.docker.example .env.docker
    
    Write-Host ""
    Write-Host "[WARNING] IMPORTANT: You need to add your Google Gemini API key!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Edit .env.docker and replace:" -ForegroundColor Yellow
    Write-Host "  GOOGLE_API_KEY=your-google-api-key-here" -ForegroundColor White
    Write-Host ""
    Write-Host "Get your API key from: https://aistudio.google.com/api-keys" -ForegroundColor Cyan
    Write-Host ""
    
    $continue = Read-Host "Press Enter after adding your API key, or type 'skip' to continue without AI features"
    
    if ($continue -ne "skip") {
        # Open the file for editing
        notepad .env.docker
        Write-Host ""
        Write-Host "Waiting for you to save and close the file..." -ForegroundColor Yellow
        Start-Sleep -Seconds 2
    }
}

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Building Docker Images..." -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "[INFO] This may take 5-10 minutes on first run..." -ForegroundColor Yellow
Write-Host ""

# Build and start services
docker-compose --env-file .env.docker up --build -d

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Green
    Write-Host "[SUCCESS] Docker Setup Complete!" -ForegroundColor Green
    Write-Host "=====================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Services Starting... (wait 30-60 seconds)" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "[LOGS] View startup logs:" -ForegroundColor Cyan
    Write-Host "  docker-compose logs -f" -ForegroundColor White
    Write-Host ""
    Write-Host "[ACCESS] Application URLs:" -ForegroundColor Cyan
    Write-Host "  Frontend:     http://localhost:3000" -ForegroundColor White
    Write-Host "  Backend API:  http://localhost:8000" -ForegroundColor White
    Write-Host "  Admin Panel:  http://localhost:8000/admin" -ForegroundColor White
    Write-Host "  API Docs:     http://localhost:8000/api/docs/" -ForegroundColor White
    Write-Host ""
    Write-Host "[CREDENTIALS] Default Login:" -ForegroundColor Cyan
    Write-Host "  Admin:    admin / admin123" -ForegroundColor White
    Write-Host "  Manager:  manager_ctp / manager123" -ForegroundColor White
    Write-Host "  Agent:    agent_ctp_1 / agent123" -ForegroundColor White
    Write-Host "  User:     user_ctp / user123" -ForegroundColor White
    Write-Host ""
    Write-Host "[COMMANDS] Useful Commands:" -ForegroundColor Cyan
    Write-Host "  Stop:     docker-compose down" -ForegroundColor White
    Write-Host "  Restart:  docker-compose restart" -ForegroundColor White
    Write-Host "  Logs:     docker-compose logs -f [service]" -ForegroundColor White
    Write-Host ""
    Write-Host "[DOCS] Read DOCKER.md for detailed documentation" -ForegroundColor Cyan
    Write-Host ""
    
    # Wait a bit and show logs
    Write-Host "Showing startup logs (Ctrl+C to exit)..." -ForegroundColor Yellow
    Start-Sleep -Seconds 3
    docker-compose logs -f
} else {
    Write-Host ""
    Write-Host "[ERROR] Docker setup failed!" -ForegroundColor Red
    Write-Host "Check the error messages above" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Common issues:" -ForegroundColor Cyan
    Write-Host "  1. Docker Desktop not running" -ForegroundColor White
    Write-Host "  2. Ports 3000, 8000, 5432, 6379 already in use" -ForegroundColor White
    Write-Host "  3. Insufficient disk space" -ForegroundColor White
    Write-Host ""
    exit 1
}
