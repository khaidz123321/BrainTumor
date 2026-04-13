@echo off
TITLE Brain Tumor Detection System
start "FastAPI" cmd /k "uvicorn ai_api:app --port 8000 --reload"
timeout /t 3 /nobreak > nul
start "Django - Web Server" cmd /k "python app.py runserver 8001"
:: ae dùng lệnh ".\run.bat " để chạy nhé. Ở terminal của web server ấn vô link local là oke