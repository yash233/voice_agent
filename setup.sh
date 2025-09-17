#!/bin/bash

# Telecom Voice Agent Setup Script
# This script sets up the virtual environment and installs all dependencies

set -e  # Exit on any error

echo "🚀 Setting up Telecom Voice Agent Environment"
echo "=============================================="

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: requirements.txt not found. Please run this script from the project root directory."
    exit 1
fi

# Check Python version
echo "🐍 Checking Python version..."
python_version=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "Python version: $python_version"

# Create virtual environment
echo "📦 Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment already exists. Removing old one..."
    rm -rf venv
fi

python3 -m venv venv
echo "✅ Virtual environment created successfully!"

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install minimal dependencies first
echo "📥 Installing minimal dependencies..."
pip install -r requirements-minimal.txt

# Try to install LiveKit (may fail due to OS compatibility)
echo "🎤 Attempting to install LiveKit dependencies..."
if pip install "livekit-agents[mcp]~=1.2" livekit-plugins; then
    echo "✅ LiveKit dependencies installed successfully!"
else
    echo "⚠️  LiveKit installation failed. This is expected on some systems."
    echo "   The voice agent will work without LiveKit for testing purposes."
fi

# Install additional dependencies
echo "📥 Installing additional dependencies..."
pip install websockets aiohttp python-dateutil orjson

# Install development dependencies
echo "🧪 Installing development dependencies..."
pip install pytest pytest-asyncio structlog

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p data logs

# Initialize database
echo "🗄️  Initializing database..."
cd app
python database/init_db.py
cd ..

echo ""
echo "🎉 Setup completed successfully!"
echo "=============================================="
echo ""
echo "📋 Next steps:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Navigate to app directory: cd app"
echo "3. Set up environment variables: python env_config.py"
echo "4. Test the system: python test_complete_setup.py"
echo "5. Start MCP server: fastmcp run mcp_server.py:mcp --transport http --port 8000"
echo ""
echo "🔧 To activate virtual environment in the future:"
echo "   source venv/bin/activate"
echo ""
echo "🚪 To deactivate virtual environment:"
echo "   deactivate"
