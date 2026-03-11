@echo off
echo ========================================
echo Smart Bank Queue Management System
echo ========================================
echo.
echo Starting the application...
echo.

REM Check if Flask is installed
python -c "import flask" 2>NUL
if errorlevel 1 (
    echo Flask is not installed. Installing now...
    pip install flask
    echo.
)

REM Check if database exists, if not initialize it
if not exist bank_queue.db (
    echo Initializing database...
    python init_db.py
    echo.
)

REM Run the application
echo Starting Flask server...
echo Browser will open automatically in a few seconds...
echo.
echo Press Ctrl+C to stop the server
echo ========================================
python app.py

pause
