#!/usr/bin/env bash
set -e
echo "=== Instalando AtlasFlame AI v1.0 (Ignis) no Linux ==="
sudo apt-get update
sudo apt-get install -y python3-venv python3-tk portaudio19-dev ffmpeg git
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "Pronto! Teste com: python atlasflame_cli.py doctor"
