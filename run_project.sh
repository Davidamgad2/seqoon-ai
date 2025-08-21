#!/bin/bash

set -e  

echo "🚀 Setting up Seqoon AI Chat Service..."

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

if ! command -v docker compose > /dev/null 2>&1; then
    print_error "docker compose is not installed. Please install it and try again."
    exit 1
fi

print_status "Cleaning up any existing containers..."
docker compose down --volumes --remove-orphans 2>/dev/null || true

print_status "Building and starting PostgreSQL and Redis..."
docker compose up -d postgres redis

print_status "Waiting for PostgreSQL to be ready..."
sleep 10

until docker exec seqoon-postgres pg_isready -U seqoon_user -d seqoon_db > /dev/null 2>&1; do
    print_status "Waiting for PostgreSQL..."
    sleep 2
done
print_success "PostgreSQL is ready!"

print_status "Starting Ollama service..."
docker compose up -d ollama

print_status "Waiting for Ollama to be ready..."
sleep 15

until curl -s http://localhost:11434/api/tags > /dev/null 2>&1; do
    print_status "Waiting for Ollama API to be ready..."
    sleep 5
done
print_success "Ollama is ready!"

print_status "Pulling Gemma3:1b model (this may take a few minutes)..."
docker exec seqoon-ollama ollama pull gemma3:1b

if [ $? -eq 0 ]; then
    print_success "Gemma3:1b model pulled successfully!"
else
    print_error "Failed to pull Gemma3:1b model. Continuing anyway..."
fi

print_status "Building and starting the main application..."
docker compose up --build -d seqoon-chat

print_status "Waiting for application to be ready..."
sleep 10

for i in {1..30}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        print_success "Application is ready!"
        break
    else
        print_status "Waiting for application to start... (attempt $i/30)"
        sleep 2
    fi
    
    if [ $i -eq 30 ]; then
        print_warning "Application might not be fully ready yet. Check logs with: docker compose logs seqoon-chat"
    fi
done

echo ""
print_success "🎉 Seqoon AI Chat Service is now running!"
echo ""
echo -e "${BLUE}📋 Service Information:${NC}"
echo "  • Application URL: http://localhost:8000"
echo "  • API Documentation: http://localhost:8000/docs"
echo "  • Health Check: http://localhost:8000/health"
echo "  • PostgreSQL: localhost:5432"
echo "  • Redis: localhost:6379"
echo "  • Ollama: http://localhost:11434"
echo ""
echo -e "${BLUE}🔧 Useful Commands:${NC}"
echo "  • View logs: docker compose logs -f seqoon-chat"
echo "  • View all logs: docker compose logs -f"
echo "  • Stop services: docker compose down"
echo "  • Restart app: docker compose restart seqoon-chat"
echo ""
echo -e "${BLUE}🧪 Quick Test:${NC}"
echo "  curl http://localhost:8000/health"
echo ""

print_status "Running quick health check..."
if curl -s http://localhost:8000/health | grep -q "healthy"; then
    print_success "Health check passed! ✅"
else
    print_warning "Health check failed. Check application logs."
fi

print_status "Setup complete! 🚀"