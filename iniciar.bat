@echo off
cd /d "%~dp0"
call venv\Scripts\activate
python -m daphne -p 8000 pos_project.asgi:application
pause