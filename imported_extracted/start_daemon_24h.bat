@echo off
cd /d "%~dp0"
echo [AtlasFlame AI v4.0 Ignis-Aegis] Iniciando modo Always-On 24/7...
:loop
python atlasflame_cli.py --profile fortress_24h_always_on daemon
echo [AtlasFlame Watchdog] Reiniciando em 3 segundos...
timeout /t 3 /nobreak >nul
goto loop
