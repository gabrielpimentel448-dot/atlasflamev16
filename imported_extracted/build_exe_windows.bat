@echo off
call .venv\Scripts\activate.bat
pip install pyinstaller
pyinstaller --noconfirm --onefile --name "AtlasFlame_AI" ^
  --add-data "atlasflame_config.json;." ^
  --add-data "atlasflame\knowledge;atlasflame\knowledge" ^
  --add-data "atlasflame\catalog;atlasflame\catalog" ^
  atlasflame_cli.py
echo Executavel gerado em: dist\AtlasFlame_AI.exe
pause
