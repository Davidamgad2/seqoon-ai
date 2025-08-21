## Table of Contents
- Overview
- Features
- Technology Stack
- Project Structure
- Setup and Installation
- Running the Service
- API Documentation
- Testing the Endpoints
- Architecture Details
- Development

## Overview

Seqoon is a chat service that allows users to ask questions to an AI model and receive responses. The service processes questions asynchronously, providing immediate feedback while generating answers in the background. It includes comprehensive user management, authentication, and chat history tracking.

## Features

- **User Authentication**: JWT-based authentication with access and refresh tokens
- **AI Chat Interface**: Integration with Ollama LLM for intelligent responses
- **Background Processing**: Asynchronous answer generation for improved user experience
- **Chat History**: Complete conversation history with pagination
- **Admin Features**: Superuser access to all chat messages
- **Database Management**: PostgreSQL with SQLModel/SQLAlchemy
- **Caching**: Redis integration for token blacklisting
- **Docker Support**: Complete containerization with docker-compose

## Technology Stack

- **Backend**: FastAPI (Python 3.12)
- **Database**: PostgreSQL with asyncpg
- **ORM**: SQLModel (built on SQLAlchemy)
- **Authentication**: JWT with python-jose
- **Password Hashing**: bcrypt via passlib
- **LLM Integration**: Ollama with OpenAI-compatible API
- **Caching**: Redis
- **Migration**: Alembic
- **Package Management**: uv
- **Containerization**: Docker & Docker Compose

## Project Structure

```
src/
├── api/v1/endpoints/          # API route handlers
│   ├── chat.py               # Chat-related endpoints
│   └── users.py              # Authentication endpoints
├── core/
│   └── config.py             # Application settings and configuration
├── db/
│   ├── base_model.py         # Base SQLModel with common fields
│   └── session.py            # Database session management
├── dependencies/
│   └── users.py              # Authentication dependencies
├── models/                   # Database models
│   ├── chat.py               # Question/answer model
│   └── users.py              # User and token blacklist models
├── schemas/                  # Pydantic schemas for API
│   ├── chat.py               # Chat request/response schemas
│   └── users.py              # User request/response schemas
├── services/                 # Business logic layer
│   ├── chat.py               # Chat service with LLM integration
│   ├── users.py              # User management service
│   └── llm/                  # LLM client implementations
│       ├── base.py           # Abstract LLM client interface
│       └── ollama.py         # Ollama client implementation
├── utils/                    # Utility functions
│   ├── auth.py               # Password hashing utilities
│   └── redis.py              # Redis client singleton
└── app.py                    # FastAPI application setup
```

### Key Components

- **`src.api.v1.endpoints.chat`**: Chat API endpoints for asking questions and retrieving history
- **`src.api.v1.endpoints.users`**: Authentication endpoints (signup, login, refresh, me, signout)
- **`src.services.chat.ChatService`**: Core chat business logic with LLM integration
- **`src.services.llm.OllamaClient`**: Ollama LLM client implementation
- **`src.models.chat.Question`**: Database model for chat messages
- **`src.models.users.User`**: Database model for users
- **`src.dependencies.users.get_current_user`**: JWT authentication dependency

## Setup and Installation

Please note that the following method will remove the docker volumes you have 
 
You can make it easy on your self :D and just user ./run_project.sh or the ps1 and it will do every thing for you please note if you are going to use windows you will need to set policy for current user scripts. 

### Prerequisites

- Python 3.12+
- Docker and Docker Compose
- Git

### Local Development Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd seqoon
   ```

2. **Install uv package manager** (if not installed):
   ```bash
   pip install uv
   ```

3. **Create virtual environment and install dependencies**:
   ```bash
   uv venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   uv sync
   ```

4. **Setup environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Configure your .env file**:
   ```env
   APP_HOST=localhost
   APP_PORT=8000
   APP_NAME=seqoon-ai
   NUMBER_OF_WORKERS=1
   DEBUG=True

   DB_HOST=localhost
   DB_PORT=5432
   DB_USER=postgres
   DB_PASSWORD=your_password
   DB_NAME=seqoon

   OLLAMA_BASE_URL=http://localhost:11434
   OLLAMA_MODEL=gemma3:1b
   REDIS_HOST=localhost
   REDIS_PORT=6379
   ```

## Running the Service

### Option 1: Docker Compose (Recommended)

Please note that you will ned to build first the docker compose service for ollama and pull the gemma3:1b

This will start all services including PostgreSQL, Redis, and Ollama:

```bash
# Start all services
docker-compose up -d --build

# Check logs
docker-compose logs -f seqoon-chat

# Stop services
docker-compose down
```

The service will be available at `http://localhost:8000`

### Option 2: Local Development

1. **Start external services**:
   ```bash
   # Start PostgreSQL and Redis
   docker-compose up -d postgres redis ollama
   ```

2. **Run database migrations**:
   ```bash
   python main.py migrate
   ```

3. **Start the development server**:
   ```bash
   python main.py runserver --dev
   ```

### Option 3: Production Mode

```bash
python main.py runserver
```

### Available Commands

The main.py script provides several management commands:

- `python main.py runserver`: Start production server
- `python main.py runserver --dev`: Start development server with auto-reload
- `python main.py migrate`: Apply database migrations
- `python main.py makemigrations <message>`: Create new migration
- `python main.py checkdb`: Check database connectivity

## API Documentation

Once the service is running, you can access:

- **API Documentation (Swagger)**: `http://localhost:8000/docs`
- **Alternative Documentation (ReDoc)**: `http://localhost:8000/redoc`
- **Health Check**: `http://localhost:8000/health`

### Authentication Flow

The API uses JWT Bearer token authentication. Most endpoints require authentication except:
- `POST /api/v1/auth/signup`
- `POST /api/v1/auth/login`
- `GET /health`

## Testing the Endpoints

You can use swagger for this


### Authentication System

The service uses a robust JWT-based authentication system:

- **Access Tokens**: Short-lived tokens (30 minutes) for API access
- **Refresh Tokens**: Longer-lived tokens (1 day) for renewing access tokens
- **Token Blacklisting**: Redis-based blacklisting for secure logout
- **Password Security**: bcrypt hashing with salt

### Chat Processing Flow

1. **Question Submission**: User submits question via `/chat/ask`
2. **Immediate Response**: Question saved to database, immediate response returned
3. **Background Processing**: LLM generates answer asynchronously
4. **Answer Update**: Database updated with generated answer
5. **History Retrieval**: Users can fetch conversation history

### Database Design

The service uses SQLModel for type-safe database operations:

- **`BaseModel`**: Common fields (id, created_at, updated_at)
- **`User`**: User accounts with authentication data
- **`Question`**: Chat messages with user relationships
- **`BlacklistedToken`**: Token blacklist for security

### LLM Integration

The `LLMClient` abstract base class allows for multiple LLM implementations:

- **Pluggable Architecture**: Easy to add new LLM providers
- **Error Handling**: Comprehensive retry logic and error management
- **JSON Response Format**: Structured responses with validation

## Development

### Code Style and Quality

The project follows Python best practices:

- **Type Hints**: Comprehensive type annotations throughout
- **Async/Await**: Proper async patterns for database and LLM operations
- **Error Handling**: Structured error responses and logging
- **Documentation**: Comprehensive docstrings and comments

### Adding New Features

1. **New API Endpoints**: Add to endpoints
2. **Business Logic**: Implement in services
3. **Database Models**: Add to models
4. **API Schemas**: Define in schemas

### Database Migrations

```bash
# Create new migration
python main.py makemigrations "description of changes"

# Apply migrations
python main.py migrate
```

### Logging

The service includes comprehensive logging configured in config.py:

- **Console Output**: Development-friendly logging
- **File Logging**: Persistent logs in `application.log`
- **Log Levels**: Configurable based on DEBUG setting

### Environment Configuration

All configuration is managed through config.py using Pydantic Settings:

- **Environment Variables**: Loaded from .env file
- **Type Validation**: Automatic type conversion and validation
- **Default Values**: Sensible defaults for development