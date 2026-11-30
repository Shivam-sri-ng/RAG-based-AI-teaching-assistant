@echo off
echo ===================================================
echo Starting RAG-Based AI Teaching Assistant Frontend
echo Interface: http://localhost:5173
echo ===================================================
cd /d "%~dp0frontend"
npm run dev
pause
