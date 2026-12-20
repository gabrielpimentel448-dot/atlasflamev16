#!/usr/bin/env bash
set -euo pipefail

TV_IP="${1:-}"
APK_PATH="${2:-android-tv-app/app/build/outputs/apk/release/app-release.apk}"

if [[ -z "$TV_IP" ]]; then
  echo "Uso: ./scripts/install_and_harden_philco_linux.sh <IP_DA_TV_PHILCO> [CAMINHO_DO_APK]"
  exit 1
fi

if [[ ! -f "$APK_PATH" ]]; then
  echo "APK nao encontrado em $APK_PATH. Tentando compilar com Gradle..."
  (cd android-tv-app && gradle assembleRelease --no-daemon)
fi

echo "[1/7] Conectando na Philco 40 Android TV ($TV_IP:5555)..."
adb connect "${TV_IP}:5555"

echo "[2/7] Diagnostico de seguranca e espaco livre (4 GB):"
adb -s "${TV_IP}:5555" shell getprop ro.build.version.release
adb -s "${TV_IP}:5555" shell df -h /data | tail -n 1

echo "[3/7] Instalando TV Tradutor IA v5.0 CyberShield APK..."
adb -s "${TV_IP}:5555" install -r "$APK_PATH"

echo "[4/7] Concedendo apenas permissoes minimas necessarias (Least Privilege)..."
adb -s "${TV_IP}:5555" shell appops set com.tvtradutor.lite SYSTEM_ALERT_WINDOW allow
adb -s "${TV_IP}:5555" shell appops set com.tvtradutor.lite PROJECT_MEDIA allow || true
adb -s "${TV_IP}:5555" shell pm grant com.tvtradutor.lite android.permission.RECORD_AUDIO || true

echo "[5/7] Blindando servico contra fechamento na TV 4 GB..."
adb -s "${TV_IP}:5555" shell dumpsys deviceidle whitelist +com.tvtradutor.lite || true

echo "[6/7] Auditoria rapida: verificando apps de terceiros com permissao de overlay na TV:"
adb -s "${TV_IP}:5555" shell dumpsys package | grep -E "SYSTEM_ALERT_WINDOW.*granted=true" | head -n 10 || true

echo "[7/7] IMPORTANTE PARA SEGURANCA DA TV:"
echo "  Apos testar o app, DESATIVE 'Depuracao USB / ADB de rede' nas Opcoes do Desenvolvedor"
echo "  para fechar a porta 5555 contra qualquer acesso nao autorizado na sua rede Wi-Fi!"
