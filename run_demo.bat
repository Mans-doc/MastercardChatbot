@echo off
REM Demo script for Mastercard Chatbot (Windows)

echo Starting Mastercard Chatbot Demo...

REM Check if virtual environment exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Initialize database
echo Initializing database...
python init_database.py

REM Start backend in background
echo Starting FastAPI backend...
start /B python main.py

REM Wait for backend to start
timeout /t 5 /nobreak >nul

REM Start frontend
echo Starting Streamlit frontend...
streamlit run streamlit_app.py

echo Demo complete!

