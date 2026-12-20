@echo off
setlocal
if "%~1"=="" (
    echo Uso: install_and_harden_philco_windows.bat IP_DA_TV [CAMINHO_APK]
    exit /b 1
)
set TV_IP=%~1
set APK_PATH=%~2
if "%APK_PATH%"=="" set APK_PATH=android-tv-app\app\build\outputs\apk\release\app-release.apk

echo [1/6] Conectando na Philco Android TV (%TV_IP%:5555)...
adb connect %TV_IP%:5555
echo [2/6] Instalando TV Tradutor IA v5.0 CyberShield...
adb -s %TV_IP%:5555 install -r "%APK_PATH%"
echo [3/6] Liberando permissoes minimas (Overlay + MediaProjection + Audio)...
adb -s %TV_IP%:5555 shell appops set com.tvtradutor.lite SYSTEM_ALERT_WINDOW allow
adb -s %TV_IP%:5555 shell appops set com.tvtradutor.lite PROJECT_MEDIA allow
adb -s %TV_IP%:5555 shell pm grant com.tvtradutor.lite android.permission.RECORD_AUDIO
echo [4/6] Protegendo servico contra encerramento por economia de RAM...
adb -s %TV_IP%:5555 shell dumpsys deviceidle whitelist +com.tvtradutor.lite
echo [5/6] Desconectando sessao ADB do PC...
adb disconnect %TV_IP%:5555
echo [6/6] DICA ANTI-HACKER: Agora desative a Depuracao USB nas configuracoes da TV Philco!
pause
