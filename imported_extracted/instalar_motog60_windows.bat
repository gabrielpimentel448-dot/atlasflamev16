@echo off
set APK=%~1
if "%APK%"=="" set APK=MotoG60-TradutorIA-v13-AtlasFlame-Android11.apk
echo [Moto G60 Android 11] Instalando %APK% via ADB...
adb install -r "%APK%"
adb shell appops set com.tvtradutor.lite SYSTEM_ALERT_WINDOW allow
adb shell pm grant com.tvtradutor.lite android.permission.RECORD_AUDIO
adb shell dumpsys deviceidle whitelist +com.tvtradutor.lite
echo [OK] AtlasFlame Tradutor IA instalado e liberado no Moto G60!
pause
