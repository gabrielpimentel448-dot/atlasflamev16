# Gamepad Universal 3D V5 — Android 11 (TV Philco 40" + PS4 / PS5 / Xbox / Switch)

## O que foi corrigido e aprimorado em relação à V4
1. **Compilação 100% corrigida**:
   - Corrigidos KeyCodes inexistentes no Android SDK (`KEYCODE_BUTTON_CIRCLE/TRIANGLE/SQUARE`).
   - Corrigido erro de compilação em `BluetoothHidGamepad.kt` (conversão de bytes unsigned no descritor HID e `Executor` no `registerApp`).
   - Corrigido erro em `TvGamepadAccessibilityService.kt` (`dispatchKeyEvent` inexistente em `AccessibilityService`, substituído por ações globais + gestos nativos do Android 11).
   - Corrigido pacote binário Wi-Fi (`WifiProtocol.kt` agora tem 17 bytes para não sobrescrever `r2Value` com o CRC) e adicionado servidor TCP real na porta 5002 em `WifiReceiverService.kt`.
   - Adicionado `<intent-filter>` de `LAUNCHER` e `LEANBACK_LAUNCHER` no `AndroidManifest.xml` (sem isso o app não aparecia na tela inicial do celular nem da TV Philco!).
   - Configurado para **Android 11 (`targetSdk 30`, `minSdk 26`)** com solicitação de permissões em tempo de execução.
2. **Design 3D + Controles**:
   - Tela paisagem fullscreen simulando controle DualShock PS4 (com Lightbar LED, Touchpad, L1/L2/R1/R2, L3/R3, D-Pad, △ ○ ✕ □, analógicos 3D com gradiente radial) e perfis PS5, PS3, Xbox One, Xbox 360 e Nintendo Switch.
   - Painel retrátil com **ajuste de tamanho dos botões (60%–150%)** e **tamanho dos analógicos (70%–140%)**, modo **MOVER** (arrasta e salva posição) e **vibração tátil** configurável.

## Como gerar o arquivo `.apk` (2 opções)

### Opção 1 — Sem instalar nada no PC (via GitHub Actions, grátis)
1. Crie um repositório no [GitHub](https://github.com/new) e envie os arquivos deste ZIP (incluindo a pasta `.github/workflows/build-apk.yml`).
2. Abra a aba **Actions** no repositório e clique em **Compilar APK Android 11**.
3. Aguarde ~2 minutos e baixe o arquivo **`GamepadUniversalV5-Android11-APK`** (dentro vem o `app-debug.apk` pronto para instalar no celular Android 11 e na TV Philco 40").

### Opção 2 — Pelo Android Studio
1. Extraia o ZIP e abra a pasta no **Android Studio** (Giraffe / Hedgehog ou superior, JDK 17).
2. Aguarde o Gradle sincronizar.
3. Vá em **Build > Build Bundle(s) / APK(s) > Build APK(s)**.
4. O APK estará em `app/build/outputs/apk/debug/app-debug.apk`.
