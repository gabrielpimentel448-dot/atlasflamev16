# Deploy Atlas Flame v26 (Termux + Android TV)

The Python API on port `8787` uses only the standard library. It does not import
FastAPI or `pydantic-core`; `api_server.py` is a separate FastAPI service and is
not the Termux entry point.

## Termux server

Use the **Termux device's LAN IP** (not the TV's IP) for the UI URL and CORS
origin. Generate a random access token locally with Python's `secrets` module;
use the same token for both processes. Start the UI server on port `8080`:

```sh
python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
export ATLAS_BIND_HOST=0.0.0.0
export ATLAS_ACCESS_TOKEN=<random-token-at-least-24-characters>
python3 imported_extracted/v26/Aether_AtlasFlame_v26_EvoLoop_App.py --serve --host 0.0.0.0 --port 8080
```

In another Termux session, set the same token and start the API:

```sh
export ATLAS_BIND_HOST=0.0.0.0
export ATLAS_API_PORT=8787
export ATLAS_ALLOWED_ORIGIN=http://<TERMUX_LAN_IP>:8080
export ATLAS_ACCESS_TOKEN=<same-random-token>
export ATLAS_TV_ADB=192.168.15.42:5555
export ATLAS_UDP_HOST=192.168.15.42
export ATLAS_UDP_PORT=8766
export ATLAS_AI_API_KEY=<provider-key>
export ATLAS_AI_API_URL=https://api.openai.com/v1/chat/completions
export ATLAS_AI_MODEL=gpt-4o-mini
python3 atlas_ai_8787.py
```

Enter `ATLAS_ACCESS_TOKEN` in the Android TV UI when prompted. It is separate
from the provider key.
The API key is read only from `ATLAS_AI_API_KEY` via `os.getenv`; do not put it
in the app, HTML, command-line arguments, or a committed file. The configured
provider endpoint must implement the OpenAI Chat Completions request/response
format. Set `ATLAS_AI_API_URL` and `ATLAS_AI_MODEL` for a compatible provider.

Both servers bind to loopback by default. Binding to `0.0.0.0` or another
non-loopback address is refused unless a sufficiently long access token is
configured. Requests from non-private IP addresses are rejected. Set
`ATLAS_ALLOWED_ORIGIN` to the exact UI origin, including scheme and port.
The deployment uses HTTP, so the access token is not encrypted in transit;
use only a trusted Wi-Fi LAN and never expose either port through router
port-forwarding. Use HTTPS if the network is not trusted.

## Android TV

Build the standalone Android project from `imported_extracted/android-tv-app`
with JDK 17, Android SDK 35, and Gradle 8.7 or newer:

```sh
cd imported_extracted/android-tv-app
gradle --no-daemon assembleDebug
adb connect 192.168.15.42:5555
adb -s 192.168.15.42:5555 install -r app/build/outputs/apk/debug/app-debug.apk
```

At first launch, enter `http://<TERMUX_LAN_IP>:8080/`. The v26 page calls
`http://<TERMUX_LAN_IP>:8787/v1/ia/traduzir` and requests the API access token
in the TV UI; the provider key remains on the Termux server.

## UDP and local network

The API sends `CMD:<action>` datagrams to `ATLAS_UDP_HOST:ATLAS_UDP_PORT`.
The UDP code currently present in the v26 Python app only handles discovery
messages, not these control commands. A compatible receiver on the TV is
required before UDP can be considered a working control fallback; ADB remains
the verified command path. Keep the two devices on a trusted LAN and do not
forward ports `8080` or `8787` to the public internet.
