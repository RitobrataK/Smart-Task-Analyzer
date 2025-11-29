#!/bin/bash

# Smart Task Analyzer Deployment Script
# This script sets up and runs the Django application

echo "🚀 Smart Task Analyzer - Deployment Script"
echo "=========================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip."
    exit 1
fi

# Navigate to project directory
cd "$(dirname "$0")/task_analyzer"

echo "📍 Project directory: $(pwd)"

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install django djangorestframework python-decouple requests

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies."
    exit 1
fi

# Run migrations
echo "🔄 Running Django migrations..."
python3 manage.py makemigrations --noinput
python3 manage.py migrate --noinput

if [ $? -ne 0 ]; then
    echo "❌ Failed to run migrations."
    exit 1
fi

# Collect static files
echo "📁 Collecting static files..."
python3 manage.py collectstatic --noinput

# Create superuser if it doesn't exist (optional)
if [ "$1" = "--create-admin" ]; then
    echo "👤 Creating superuser..."
    python3 manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Superuser created: admin/admin123')
else:
    print('Superuser already exists')
"
fi

# Start the development server
echo "🌐 Starting Django development server..."
echo "📱 The application will be available at: http://localhost:8000"
echo "🛑 Press Ctrl+C to stop the server"
echo ""

python3 manage.py runserver 0.0.0.0:8000