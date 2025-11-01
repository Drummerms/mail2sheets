#!/bin/bash
# Quick setup script for mail2sheets

echo "============================================================"
echo "  mail2sheets - Setup"
echo "============================================================"
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version || { echo "❌ Python 3 is required"; exit 1; }
echo "✅ Python 3 found"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt || { echo "❌ Failed to install dependencies"; exit 1; }
echo "✅ Dependencies installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo "⚠️  Please edit .env and add your SPREADSHEET_ID"
else
    echo "✅ .env file already exists"
fi
echo ""

# Check for credentials file
if [ ! -f credentials.json ]; then
    echo "⚠️  credentials.json not found"
    echo ""
    echo "To complete setup:"
    echo "1. Go to https://console.cloud.google.com/"
    echo "2. Create a Service Account and download credentials"
    echo "3. Save the file as 'credentials.json' in this directory"
    echo "4. Share your Google Sheet with the service account email"
else
    echo "✅ credentials.json found"
fi
echo ""

echo "============================================================"
echo "Setup complete! Next steps:"
echo "1. Edit .env and set your SPREADSHEET_ID"
echo "2. Ensure credentials.json is in place"
echo "3. Run: python3 main.py"
echo "============================================================"
