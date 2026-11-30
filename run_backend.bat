@echo off
echo ===================================================
echo Starting RAG-Based AI Teaching Assistant Backend
echo Endpoint: http://127.0.0.1:8000
echo Docs: http://127.0.0.1:8000/docs
echo ===================================================
cd /d "%~dp0"
call venv\Scripts\activate.bat
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
pause
