#!/usr/bin/env bash
# Instalador 1-Clique do Serviço Linux AtlasFlame AI v4.5 (Ignis-Aegis Deploy)
# Modos:
#   ./deploy/install_linux_service.sh              -> Instala como serviço systemd --user (ideal p/ Notebook Linux, sem sudo)
#   ./deploy/install_linux_service.sh --system     -> Instala como serviço de sistema 24/7 (/etc/systemd/system, requer sudo)
#   ./deploy/install_linux_service.sh --uninstall  -> Remove o serviço instalado

set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON_BIN="$(command -v python3 || echo /usr/bin/python3)"
MODE="${1:---user}"
PROFILE="${2:-notebook_linux_eco}"

if [[ "$MODE" == "--uninstall" ]]; then
  echo "[AtlasFlame] Removendo serviço systemd --user..."
  systemctl --user disable --now atlasflame.service 2>/dev/null || true
  rm -f "$HOME/.config/systemd/user/atlasflame.service"
  systemctl --user daemon-reload 2>/dev/null || true
  echo "[AtlasFlame] Serviço removido."
  exit 0
fi

if [[ "$MODE" == "--system" ]]; then
  echo "[AtlasFlame] Instalando serviço de sistema 24/7 (/etc/systemd/system/atlasflame.service)..."
  sudo tee /etc/systemd/system/atlasflame.service >/dev/null <<EOF
[Unit]
Description=AtlasFlame AI v4.5 (Ignis-Aegis) Always-On Translation & Security Daemon
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=${APP_DIR}
ExecStart=${PYTHON_BIN} ${APP_DIR}/atlasflame_cli.py --profile fortress_24h_always_on daemon
Restart=always
RestartSec=3
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
Nice=5
MemoryMax=2048M
Environment=PYTHONUNBUFFERED=1
Environment=OMP_NUM_THREADS=2

[Install]
WantedBy=multi-user.target
EOF
  sudo systemctl daemon-reload
  sudo systemctl enable --now atlasflame.service
  sudo systemctl status atlasflame.service --no-pager || true
  exit 0
fi

# Padrão: systemd --user otimizado para Notebook Linux (sem necessidade de root)
UNIT_DIR="$HOME/.config/systemd/user"
mkdir -p "$UNIT_DIR"
cat > "${UNIT_DIR}/atlasflame.service" <<EOF
[Unit]
Description=AtlasFlame AI v4.5 (Ignis-Aegis) — Notebook Linux Eco Daemon
After=network-online.target

[Service]
Type=simple
WorkingDirectory=${APP_DIR}
ExecStart=${PYTHON_BIN} ${APP_DIR}/atlasflame_cli.py --profile ${PROFILE} daemon
Restart=always
RestartSec=4
Nice=10
CPUQuota=65%
MemoryMax=1536M
Environment=PYTHONUNBUFFERED=1
Environment=OMP_NUM_THREADS=2
Environment=OPENBLAS_NUM_THREADS=2

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable --now atlasflame.service
loginctl enable-linger "$USER" 2>/dev/null || true
echo "[AtlasFlame AI v4.5] Serviço ativo! Verifique com: systemctl --user status atlasflame.service"
echo "  Web Studio: http://127.0.0.1:8765"
echo "  Pasta de tradução automática: ${APP_DIR}/inbox -> ${APP_DIR}/outbox"
