# AtlasFlame AI v4.5 (Ignis-Aegis Deploy) — Imagem Hardened Otimizada para Notebook Linux & Servidor 24h
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    OMP_NUM_THREADS=2 \
    OPENBLAS_NUM_THREADS=2 \
    MALLOC_ARENA_MAX=2

# Dependências mínimas de sistema (FFmpeg p/ áudio/IPTV + libs OpenCV headless)
RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg \
        libglib2.0-0 \
        libsm6 \
        libxext6 \
        libxrender1 \
        curl \
    && rm -rf /var/lib/apt/lists/*

# Usuário não-root dedicado (blindagem anti-escalação de privilégios)
RUN useradd --create-home --shell /bin/bash --uid 10001 atlasflame
WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && \
    pip install numpy requests cryptography pypdf python-docx openpyxl opencv-python-headless Pillow

COPY . /app
RUN mkdir -p /app/inbox /app/outbox /app/output/security /app/output/training && \
    chown -R atlasflame:atlasflame /app

USER atlasflame

EXPOSE 8765

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -fsS http://127.0.0.1:8765/api/daemon/health || exit 1

ENTRYPOINT ["python3", "atlasflame_cli.py"]
CMD ["--profile", "notebook_linux_eco", "daemon"]
