#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

REPO_URL="https://github.com/gabrielpimentel448-dot/atlas-flame-max-smart-tv-philco-android.git"
WORK_DIR="$HOME/AtlasFlame_Max_TV"
ZIP_TMP="$HOME/atlas_drive_tmp"
API_DIR="$WORK_DIR/api_legendas"
PORT_APP="${ATLAS_PORT:-8080}"
PORT_API="${ATLAS_API_PORT:-8787}"

echo "=== 1. Verificando dependencias no Termux ==="
for cmd in python3 git unzip; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    pkg install -y "$cmd"
  fi
done

mkdir -p "$WORK_DIR" "$ZIP_TMP" "$API_DIR"

echo "=== 2. Localizando ou extraindo pacote Atlas Flame ==="
ATLAS_ZIP=$(find "$HOME/storage/downloads" "$HOME/storage/shared" -maxdepth 3 -iname "*AtlasFlame*v25*.zip" 2>/dev/null | head -n 1 || true)

if [ -z "$ATLAS_ZIP" ] && command -v rclone >/dev/null 2>&1; then
  rclone copy "gdrive:" "$ZIP_TMP" --include "*AtlasFlame*" --max-depth 3 2>/dev/null || true
  ATLAS_ZIP=$(find "$ZIP_TMP" -iname "*AtlasFlame*v25*.zip" 2>/dev/null | head -n 1 || true)
fi

if [ -n "$ATLAS_ZIP" ]; then
  echo "Extraindo: $ATLAS_ZIP"
  unzip -o "$ATLAS_ZIP" -d "$WORK_DIR/drive_atlas/extraido"
else
  echo "Aviso: ZIP nao encontrado em Downloads/rclone; mantendo arquivos existentes em $WORK_DIR."
fi

echo "=== 3. Gerando API de legendas (Gemini + OpenAI com fallback) ==="
cat << 'PYEOF' > "$API_DIR/server.py"
import os
import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx

app = FastAPI(title="Atlas Flame Legend API", version="1.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_KEY = os.getenv("OPENAI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


class LegendaReq(BaseModel):
    texto: str
    origem: str = "auto"
    destino: str = "pt-BR"
    provider: str = "auto"  # auto | gemini | openai
    formato: str = "json"   # json | srt | vtt
    indice: int = 1
    duracao_ms: int = 3500


def fmt_srt(ms: int) -> str:
    h, r = divmod(ms, 3600000)
    m, r = divmod(r, 60000)
    s, ms = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_vtt(ms: int) -> str:
    return fmt_srt(ms).replace(",", ".")


async def traduzir_gemini(texto: str, origem: str, destino: str) -> str:
    if not GEMINI_KEY:
        raise RuntimeError("GEMINI_API_KEY nao configurada")
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_KEY}"
    )
    prompt = (
        f"Traduza para {destino} (origem: {origem}). "
        f"Retorne APENAS a legenda final, sem aspas:
{texto}"
    )
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.post(url, json={"contents": [{"parts": [{"text": prompt}]}]})
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()


async def traduzir_openai(texto: str, origem: str, destino: str) -> str:
    if not OPENAI_KEY:
        raise RuntimeError("OPENAI_API_KEY nao configurada")
    headers = {
        "Authorization": f"Bearer {OPENAI_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": OPENAI_MODEL,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": f"Tradutor de legendas para TV. Saida apenas em {destino}."},
            {"role": "user", "content": f"[{origem} -> {destino}] {texto}"},
        ],
    }
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=payload,
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()


@app.get("/health")
def health():
    return {
        "ok": True,
        "gemini_configured": bool(GEMINI_KEY),
        "openai_configured": bool(OPENAI_KEY),
        "gemini_model": GEMINI_MODEL,
        "openai_model": OPENAI_MODEL,
    }


@app.post("/v1/legendas/traduzir")
async def traduzir(req: LegendaReq):
    ordem = ["gemini", "openai"] if req.provider == "auto" else [req.provider]
    ultimo_erro = None
    for provedor in ordem:
        try:
            t0 = time.perf_counter()
            if provedor == "gemini":
                legenda = await traduzir_gemini(req.texto, req.origem, req.destino)
            elif provedor == "openai":
                legenda = await traduzir_openai(req.texto, req.origem, req.destino)
            else:
                raise RuntimeError("Provider invalido")
            lat_ms = round((time.perf_counter() - t0) * 1000, 1)
            fim_ms = req.indice * req.duracao_ms
            ini_ms = max(0, fim_ms - req.duracao_ms)
            bloco = None
            if req.formato == "srt":
                bloco = f"{req.indice}\n{fmt_srt(ini_ms)} --> {fmt_srt(fim_ms)}\n{legenda}\n"
            elif req.formato == "vtt":
                bloco = f"{fmt_vtt(ini_ms)} --> {fmt_vtt(fim_ms)}\n{legenda}\n"
            return {
                "provider": provedor,
                "latencia_ms": lat_ms,
                "legenda": legenda,
                "bloco": bloco,
            }
        except Exception as e:
            ultimo_erro = str(e)
    raise HTTPException(status_code=502, detail=ultimo_erro or "Falha nos provedores")
PYEOF

echo "=== 4. Iniciando servidores locais (com wake-lock se disponivel) ==="
termux-wake-lock 2>/dev/null || true
pkill -f "http.server $PORT_APP" 2>/dev/null || true
pkill -f "uvicorn.*$PORT_API" 2>/dev/null || true

cd "$WORK_DIR"
PY_APP=$(find . -maxdepth 3 -iname "*AtlasFlame*.py" | head -n 1 || true)
if [ -n "$PY_APP" ]; then
  setsid python3 "$PY_APP" --serve --host 0.0.0.0 --port "$PORT_APP" > "$HOME/atlasflame_srv.log" 2>&1 < /dev/null &
else
  setsid python3 -m http.server "$PORT_APP" --bind 0.0.0.0 > "$HOME/atlasflame_srv.log" 2>&1 < /dev/null &
fi

if python3 -c "import fastapi, uvicorn, httpx" 2>/dev/null; then
  setsid uvicorn api_legendas.server:app --host 0.0.0.0 --port "$PORT_API" > "$HOME/atlas_legendas.log" 2>&1 < /dev/null &
else
  echo "Aviso: instale fastapi, uvicorn e httpx (pip install fastapi uvicorn httpx pydantic) para subir a API."
fi

sleep 2
IP_LOCAL=$(ip -4 addr show wlan0 2>/dev/null | grep -oE '([0-9]{1,3}\.){3}[0-9]{1,3}' | head -n 1 || true)
echo "App/UI: http://127.0.0.1:${PORT_APP} | TV Philco: http://${IP_LOCAL:-IP_DA_TV}:${PORT_APP}"
echo "API:    http://127.0.0.1:${PORT_API}/docs"

echo "=== 5. Enviando para o GitHub ==="
if [ ! -d "$WORK_DIR/.git" ]; then
  git init -b main
fi
git config user.name "gabrielpimentel448-dot"
git config user.email "gabrielpimentel448@proton.me"
git add -A
git commit -m "Atlas Flame Max Smart TV Philco Android" --allow-empty
git remote add origin "$REPO_URL" 2>/dev/null || git remote set-url origin "$REPO_URL"
git push -u origin main || git push -u origin main --force
echo "Concluido!"
