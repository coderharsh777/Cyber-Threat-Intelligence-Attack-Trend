#!/bin/bash

echo "============================================"
echo "Cyber Threat Intelligence Dashboard"
echo "Quick Start Script"
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "[1/5] Checking Python installation..."
python3 --version
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "[2/5] Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to create virtual environment"
        exit 1
    fi
    echo "Virtual environment created successfully!"
else
    echo "[2/5] Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "[3/5] Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to activate virtual environment"
    exit 1
fi
echo ""

# Install dependencies
echo "[4/5] Installing dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo "Dependencies installed successfully!"
echo ""

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "[INFO] No .env file found. Creating from template..."
    cp .env.example .env
    echo ""
    echo "============================================"
    echo "IMPORTANT: Configure your API keys!"
    echo "============================================"
    echo "Edit the .env file with your API keys:"
    echo "- AlienVault OTX API Key"
    echo "- AbuseIPDB API Key"
    echo "- Kaggle Credentials"
    echo ""
    echo "The dashboard will work with MOCK DATA if keys are not provided."
    echo ""
    read -p "Press Enter to continue..."
fi

echo "[5/5] Starting dashboard..."
echo ""
echo "============================================"
echo "Dashboard will open at: http://localhost:8501"
echo "Press Ctrl+C to stop the dashboard"
echo "============================================"
echo ""

streamlit run app.py
