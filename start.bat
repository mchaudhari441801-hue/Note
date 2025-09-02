@echo off
echo Starting NoteVidX Application...
echo.

echo Installing Python dependencies...
cd backend
pip install -r ..\requirements.txt
echo.

echo Installing Node.js dependencies...
cd ..\frontend
npm install
echo.

echo Starting Backend Server...
start "NoteVidX Backend" cmd /k "cd backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"
echo Backend server starting on http://localhost:8000
echo.

echo Starting Frontend Server...
start "NoteVidX Frontend" cmd /k "cd frontend && npm start"
echo Frontend server starting on http://localhost:3000
echo.

echo NoteVidX is starting up!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Press any key to exit this launcher...
pause > nul 