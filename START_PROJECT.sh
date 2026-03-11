#!/bin/bash

echo "========================================"
echo "Smart Bank Queue Management System"
echo "========================================"
echo ""
echo "Starting the application..."
echo ""

# Check if Flask is installed
python3 -c "import flask" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Flask is not installed. Installing now..."
    pip3 install flask
    echo ""
fi

# Check if database exists, if not initialize it
if [ ! -f bank_queue.db ]; then
    echo "Initializing database..."
    python3 init_db.py
    echo ""
fi

# Run the application
echo "Starting Flask server..."
echo "Browser will open automatically in a few seconds..."
echo ""
echo "Press Ctrl+C to stop the server"
echo "========================================"
python3 app.py
