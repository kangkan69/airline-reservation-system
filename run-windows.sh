#!/bin/bash

# This script is for running the project on WINDOWS using Git Bash.

echo "Starting the Python backend server..."
# Run the python server in the background (&)
python backend/app.py &

echo "Waiting for the server to start..."
sleep 3

echo "Opening the frontend in your default browser..."
# Use 'start' for Windows
start frontend/index.html

echo "Project is now running!"