#!/usr/bin/env bash
set -e
APK="${1:-MotoG60-TradutorIA-v13-AtlasFlame-Android11.apk}"
echo "[Moto G60 Android 11] Instalando $APK via ADB..."
adb install -r "$APK"
adb shell appops set com.tvtradutor.lite SYSTEM_ALERT_WINDOW allow
adb shell pm grant com.tvtradutor.lite android.permission.RECORD_AUDIO || true
adb shell dumpsys deviceidle whitelist +com.tvtradutor.lite || true
echo "[OK] AtlasFlame Tradutor IA instalado e liberado em segundo plano no Moto G60!"
