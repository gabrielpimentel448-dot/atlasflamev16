#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
echo "[AtlasFlame AI v4.0 Ignis-Aegis] Iniciando modo Always-On 24/7 com auto-recuperação..."
while true; do
  python3 atlasflame_cli.py --profile fortress_24h_always_on daemon || true
  echo "[AtlasFlame Watchdog Shell] Processo encerrado inesperadamente. Reiniciando em 3s..."
  sleep 3
done
