#!/bin/bash
# Demo script for Mastercard Chatbot

echo "🚀 Starting Mastercard Chatbot Demo..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
source venv/bin/activate  # For Linux/Mac
# venv\Scripts\activate  # For Windows

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Initialize database
echo "Initializing database..."
python init_database.py

# Start backend in background
echo "Starting FastAPI backend..."
python main.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 5

# Start frontend
echo "Starting Streamlit frontend..."
streamlit run streamlit_app.py

# Cleanup
kill $BACKEND_PID 2>/dev/null

echo "Demo complete!"

