#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -d ".venv" ]]; then python3 -m venv .venv; fi
source .venv/bin/activate
pip install -q -r requirements.txt
echo "Iniciando TV Tradutor IA v5.0 CyberShield..."
python3 server.py
