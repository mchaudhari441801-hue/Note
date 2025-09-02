#!/bin/bash

echo "Starting NoteVidX Application..."
echo

echo "Installing Python dependencies..."
cd backend
pip install -r ../requirements.txt
echo

echo "Installing Node.js dependencies..."
cd ../frontend
npm install
echo

echo "Starting Backend Server..."
cd ../backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
echo "Backend server starting on http://localhost:8000 (PID: $BACKEND_PID)"
echo

echo "Starting Frontend Server..."
cd ../frontend
npm start &
FRONTEND_PID=$!
echo "Frontend server starting on http://localhost:3000 (PID: $FRONTEND_PID)"
echo

echo "NoteVidX is starting up!"
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo
echo "Press Ctrl+C to stop both servers..."

# Wait for user to stop
trap "echo 'Stopping servers...'; kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait 