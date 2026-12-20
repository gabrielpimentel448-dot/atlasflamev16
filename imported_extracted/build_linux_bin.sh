#!/usr/bin/env bash
set -e
source .venv/bin/activate
pip install pyinstaller
pyinstaller --noconfirm --onefile --name "AtlasFlame_AI"   --add-data "atlasflame_config.json:."   --add-data "atlasflame/knowledge:atlasflame/knowledge"   --add-data "atlasflame/catalog:atlasflame/catalog"   atlasflame_cli.py
echo "Binário gerado em: dist/AtlasFlame_AI"
