@echo off
echo ==========================================================
echo Starting RAG-Based AI Teaching Assistant Full-Stack System
echo ==========================================================
start "RAG Backend (FastAPI)" cmd /k "%~dp0run_backend.bat"
ping 127.0.0.1 -n 4 >nul
start "RAG Frontend (React)" cmd /k "%~dp0run_frontend.bat"
echo System launching... Check browser at http://localhost:5173
