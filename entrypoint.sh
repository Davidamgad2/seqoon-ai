#!/bin/bash

# Wait for database to be ready and check connection
echo "Checking database connection..."
python main.py checkdb

# Run migrations directly with alembic from the correct directory
echo "Running database migrations..."
alembic upgrade head

# Start the application
echo "Starting application..."
exec python main.py runserver
