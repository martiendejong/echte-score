@echo off
rem Echte Score: lokale applicatie starten (alleen bereikbaar vanaf deze pc)
cd /d "%~dp0"
set PORT=8793
echo Echte Score draait op http://127.0.0.1:%PORT%  (stoppen met Ctrl+C)
start "" http://127.0.0.1:%PORT%
python -m uvicorn app.main:app --host 127.0.0.1 --port %PORT%
