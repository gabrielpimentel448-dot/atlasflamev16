@echo off
echo === Instalando AtlasFlame AI v1.0 (Ignis) no Windows ===
python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
echo Pronto! Teste com: python atlasflame_cli.py doctor
pause
