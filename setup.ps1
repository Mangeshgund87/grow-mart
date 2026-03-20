# Development Setup Scripts

# Windows PowerShell setup script
Write-Host "Setting up Grow Mart development environment..." -ForegroundColor Green

# Check Python installation
try {
    $pythonVersion = python --version
    Write-Host "Found $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "Python not found! Please install Python 3.11+" -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host "Creating virtual environment..." -ForegroundColor Yellow
python -m venv venv

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Install dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Copy environment file
if (!(Test-Path ".env")) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "Please edit .env file with your configuration" -ForegroundColor Cyan
}

# Check MySQL
Write-Host "Checking MySQL connection..." -ForegroundColor Yellow
try {
    mysql --version
    Write-Host "MySQL found. Please ensure it's running and database 'grow_mart' exists" -ForegroundColor Green
} catch {
    Write-Host "MySQL not found in PATH. Please install MySQL 8.0+" -ForegroundColor Red
}

# Check Redis
Write-Host "Checking Redis..." -ForegroundColor Yellow
try {
    redis-cli ping
    Write-Host "Redis is running" -ForegroundColor Green
} catch {
    Write-Host "Redis not running. Please start Redis server" -ForegroundColor Yellow
}

Write-Host "Setup complete! Run 'python app.py' to start the application" -ForegroundColor Green
Write-Host "Application will be available at http://localhost:5000" -ForegroundColor Cyan