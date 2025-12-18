#!/bin/bash

# Digital Farm Management Portal - Launch Script
# This script will start your Flask application

echo "🐷🐔 Digital Farm Management Portal"
echo "======================================"
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run the setup first."
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ Environment file (.env) not found!"
    echo "Please create .env file with your MongoDB connection string."
    echo "See MONGODB_SETUP.md for instructions."
    exit 1
fi

echo "✅ Starting Flask application..."
echo "🌐 Application will be available at: http://localhost:5000"
echo "🛑 Press Ctrl+C to stop the server"
echo ""

# Activate virtual environment and run the application
source .venv/bin/activate
python app.py
