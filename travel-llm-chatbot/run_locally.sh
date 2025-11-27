#!/bin/bash

# Function to kill the backend process on exit
cleanup() {
    echo "Stopping backend..."
    kill $BACKEND_PID
}

# Trap exit signals
trap cleanup EXIT

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment with Python 3.11..."
    # Try to find python3.11
    if command -v python3.11 &> /dev/null; then
        python3.11 -m venv venv
    elif command -v /opt/homebrew/bin/python3.11 &> /dev/null; then
        /opt/homebrew/bin/python3.11 -m venv venv
    else
        echo "Python 3.11 not found. Attempting to install..."
        brew install python@3.11
        /opt/homebrew/bin/python3.11 -m venv venv
    fi
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Start Backend in background
echo "Starting Backend..."
python -m uvicorn src.api.app:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait for backend to start
echo "Waiting for backend to initialize..."
sleep 5

# Start Frontend
echo "Starting Frontend..."
export BACKEND_URL="http://localhost:8000"
python -m streamlit run src/ui/app.py --server.port 8501
