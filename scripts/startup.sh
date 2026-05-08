#!/bin/bash
# Startup script for development

set -e

echo "🚀 Starting Mega AI Orchestration Platform"

# Check if .env exists
if [ ! -f .env ]; then
    echo "📋 Creating .env from .env.example"
    cp .env.example .env
    echo "⚙️  Created .env. Please review and adjust if needed."
fi

# Check Python version
python_version=$(python3 --version 2>&1 | grep -oP '(?<=Python ).*')
echo "✓ Python version: $python_version"

# Check if venv exists
if [ ! -d venv ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
source venv/bin/activate || . venv/Scripts/activate

echo "✓ Virtual environment activated"

# Install dependencies
echo "📚 Installing dependencies..."
pip install -e . > /dev/null 2>&1
echo "✓ Dependencies installed"

# Show startup options
echo ""
echo "📊 Startup Options:"
echo ""
echo "1. Docker (Recommended for full stack):"
echo "   docker compose up"
echo ""
echo "2. Local Development:"
echo "   python main.py"
echo ""
echo "3. With Docker Compose:"
echo "   docker compose up -d"
echo "   docker compose logs -f"
echo ""
echo "4. Run Evaluations:"
echo "   python run_evaluations.py"
echo ""
echo "5. Generate Sample Data:"
echo "   python scripts/generate_sample_data.py"
echo ""
echo "✅ Ready to start! Choose an option above."
