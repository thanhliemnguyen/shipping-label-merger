#!/bin/bash

# Shipping Label Merger - Startup Script
# Launches the Flask application on port 8082

set -e

PORT=8082
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check if port 8082 is already in use
if lsof -i :"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "ERROR: Port $PORT is already in use."
    echo "Please stop the process using port $PORT and try again."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt --quiet

# Launch the Flask application
echo "Starting Shipping Label Merger on http://localhost:$PORT"
python3 app.py
