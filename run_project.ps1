param(
    [switch]$Clean = $false
)

$ErrorActionPreference = "Stop"

function Write-Status {
    param($Message)
    Write-Host "[INFO] $Message" -ForegroundColor Blue
}

function Write-Success {
    param($Message)
    Write-Host "[SUCCESS] $Message" -ForegroundColor Green
}

function Write-Warning {
    param($Message)
    Write-Host "[WARNING] $Message" -ForegroundColor Yellow
}

function Write-Error {
    param($Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

Write-Host "🚀 Setting up Seqoon AI Chat Service..." -ForegroundColor Cyan

try {
    docker info | Out-Null
} catch {
    Write-Error "Docker is not running. Please start Docker Desktop and try again."
    exit 1
}

try {
    docker-compose --version | Out-Null
} catch {
    Write-Error "docker-compose is not available. Please install Docker Desktop or Docker Compose."
    exit 1
}

if ($Clean) {
    Write-Status "Cleaning up any existing containers and volumes..."
    try {
        docker-compose down --volumes --remove-orphans
    } catch {
        Write-Warning "No existing containers to clean up."
    }
}

Write-Status "Building and starting PostgreSQL and Redis..."
docker-compose up -d postgres redis

Write-Status "Waiting for PostgreSQL to be ready..."
Start-Sleep -Seconds 10

$postgresReady = $false
$attempts = 0
do {
    try {
        $attempts++
        docker exec seqoon-postgres pg_isready -U seqoon_user -d seqoon_db | Out-Null
        $postgresReady = $true
        Write-Success "PostgreSQL is ready!"
    } catch {
        if ($attempts -lt 30) {
            Write-Status "Waiting for PostgreSQL... (attempt $attempts/30)"
            Start-Sleep -Seconds 2
        } else {
            Write-Error "PostgreSQL failed to start after 30 attempts."
            exit 1
        }
    }
} while (-not $postgresReady -and $attempts -lt 30)

Write-Status "Starting Ollama service..."
docker-compose up -d ollama

Write-Status "Waiting for Ollama to be ready..."
Start-Sleep -Seconds 15

$ollamaReady = $false
$attempts = 0
do {
    try {
        $attempts++
        $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -Method Get -TimeoutSec 5
        if ($response.StatusCode -eq 200) {
            $ollamaReady = $true
            Write-Success "Ollama is ready!"
        }
    } catch {
        if ($attempts -lt 30) {
            Write-Status "Waiting for Ollama API to be ready... (attempt $attempts/30)"
            Start-Sleep -Seconds 5
        } else {
            Write-Warning "Ollama may not be fully ready, but continuing..."
            break
        }
    }
} while (-not $ollamaReady -and $attempts -lt 30)

Write-Status "Pulling Gemma3:1b model (this may take a few minutes)..."
try {
    docker exec seqoon-ollama ollama pull gemma3:1b
    Write-Success "Gemma3:1b model pulled successfully!"
} catch {
    Write-Warning "Failed to pull Gemma3:1b model. The application may not work properly."
}

Write-Status "Building and starting the main application..."
docker-compose up --build -d seqoon-chat

Write-Status "Waiting for application to be ready..."
Start-Sleep -Seconds 10

$appReady = $false
for ($i = 1; $i -le 30; $i++) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get -TimeoutSec 5
        if ($response.StatusCode -eq 200) {
            Write-Success "Application is ready!"
            $appReady = $true
            break
        }
    } catch {
        Write-Status "Waiting for application to start... (attempt $i/30)"
        Start-Sleep -Seconds 2
    }
}

if (-not $appReady) {
    Write-Warning "Application might not be fully ready yet. Check logs with: docker-compose logs seqoon-chat"
}

Write-Host ""
Write-Success "🎉 Seqoon AI Chat Service is now running!"
Write-Host ""
Write-Host "📋 Service Information:" -ForegroundColor Blue
Write-Host "  • Application URL: http://localhost:8000"
Write-Host "  • API Documentation: http://localhost:8000/docs"
Write-Host "  • Health Check: http://localhost:8000/health"
Write-Host "  • PostgreSQL: localhost:5432"
Write-Host "  • Redis: localhost:6379"
Write-Host "  • Ollama: http://localhost:11434"
Write-Host ""
Write-Host "🔧 Useful Commands:" -ForegroundColor Blue
Write-Host "  • View logs: docker-compose logs -f seqoon-chat"
Write-Host "  • View all logs: docker-compose logs -f"
Write-Host "  • Stop services: docker-compose down"
Write-Host "  • Restart app: docker-compose restart seqoon-chat"
Write-Host ""
Write-Host "🧪 Quick Test:" -ForegroundColor Blue
Write-Host "  Invoke-WebRequest -Uri http://localhost:8000/health"
Write-Host ""

Write-Status "Running quick health check..."
try {
    $healthResponse = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get -TimeoutSec 10
    if ($healthResponse.Content -like "*healthy*") {
        Write-Success "Health check passed! ✅"
    } else {
        Write-Warning "Health check response unexpected. Check application logs."
    }
} catch {
    Write-Warning "Health check failed. Check application logs with: docker-compose logs seqoon-chat"
}

Write-Status "Setup complete! 🚀"