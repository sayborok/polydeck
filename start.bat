@echo off
setlocal
if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment not found. Run: python -m venv .venv ^&^& .venv\Scripts\pip install -r backend\requirements.txt
    exit /b 1
)
".venv\Scripts\python.exe" run.py %*
