@echo off
cd /d "%~dp0"
if not exist .venv ( python -m venv .venv )
call .venv\Scripts\activate.bat
pip install -q -r requirements.txt
echo Iniciando TV Tradutor IA v5.0 CyberShield...
python server.py
pause
