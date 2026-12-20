#!/data/data/com.termux/files/usr/bin/bash
# ═══════════════════════════════════════════════════════════════
# ATLAS FLAME — EXPORTAR TUDO
# Extrai todos os códigos, relatórios e arquivos salvos
# ═══════════════════════════════════════════════════════════════
set -e

ROOT="$HOME/atlas_flame_v26"
EXPORT_DIR="$ROOT/export_$(date +%Y%m%d_%H%M%S)"
ARCHIVE="$ROOT/atlas_flame_export_$(date +%Y%m%d_%H%M%S).tar.gz"

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║           ATLAS FLAME — EXTRAÇÃO COMPLETA                     ║"
echo "╚══════════════════════════════════════════════════════════════╝"

mkdir -p "$EXPORT_DIR"

# ── 1) Copiar todos os códigos Python ─────────────────────────
echo
echo "[1/5] Copiando códigos Python..."
find "$ROOT" -maxdepth 2 -name "*.py" -type f 2>/dev/null | while read -r f; do
    rel="${f#$ROOT/}"
    dest="$EXPORT_DIR/code/$(dirname "$rel")"
    mkdir -p "$dest"
    cp "$f" "$dest/"
    echo "  ✓ $rel"
done

# ── 2) Copiar todos os relatórios JSON ────────────────────────
echo
echo "[2/5] Copiando relatórios JSON..."
find "$ROOT" -maxdepth 2 -name "*.json" -type f 2>/dev/null | while read -r f; do
    rel="${f#$ROOT/}"
    dest="$EXPORT_DIR/reports/$(dirname "$rel")"
    mkdir -p "$dest"
    cp "$f" "$dest/"
    echo "  ✓ $rel"
done

# ── 3) Copiar scripts shell ───────────────────────────────────
echo
echo "[3/5] Copiando scripts shell..."
find "$ROOT" -maxdepth 2 -name "*.sh" -type f 2>/dev/null | while read -r f; do
    rel="${f#$ROOT/}"
    dest="$EXPORT_DIR/scripts/$(dirname "$rel")"
    mkdir -p "$dest"
    cp "$f" "$dest/"
    chmod +x "$dest/$(basename "$f")"
    echo "  ✓ $rel"
done

# ── 4) Gerar manifesto com checksums ──────────────────────────
echo
echo "[4/5] Gerando manifesto..."
{
    echo "# Atlas Flame — Manifesto de Exportação"
    echo "# Gerado em: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "# Host: $(uname -a)"
    echo "#"
    echo "# SHA256 | Tamanho | Caminho relativo"
    echo "#"
    cd "$ROOT"
    find . -maxdepth 2 -type f \( -name "*.py" -o -name "*.json" -o -name "*.sh" \) 2>/dev/null \
        | sort | while read -r f; do
            sha=$(sha256sum "$f" 2>/dev/null | cut -d' ' -f1)
            size=$(stat -c%s "$f" 2>/dev/null || echo 0)
            printf "%s | %8s | %s\n" "$sha" "$size" "$f"
        done
} > "$EXPORT_DIR/MANIFEST.txt"
echo "  ✓ MANIFEST.txt"

# ── 5) Criar árvore de diretórios ─────────────────────────────
echo
echo "[5/5] Gerando árvore de arquivos..."
find "$ROOT" -maxdepth 2 -type f \( -name "*.py" -o -name "*.json" -o -name "*.sh" \) 2>/dev/null \
    | sort > "$EXPORT_DIR/FILE_LIST.txt"
echo "  ✓ FILE_LIST.txt ($(wc -l < "$EXPORT_DIR/FILE_LIST.txt") arquivos)"

# ── Empacotar tudo em .tar.gz ─────────────────────────────────
echo
echo "Empacotando em arquivo único..."
tar -czf "$ARCHIVE" -C "$ROOT" "$(basename "$EXPORT_DIR")" 2>/dev/null

# ── Resumo final ──────────────────────────────────────────────
echo
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                  EXTRAÇÃO CONCLUÍDA ✓                          ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo
echo "Diretório de exportação : $EXPORT_DIR"
echo "Arquivo compactado      : $ARCHIVE"
echo "Tamanho do pacote       : $(du -h "$ARCHIVE" | cut -f1)"
echo
echo "Conteúdo do pacote:"
echo "  code/       → scripts Python (.py)"
echo "  reports/    → relatórios JSON (.json)"
echo "  scripts/    → scripts shell (.sh)"
echo "  MANIFEST.txt → checksums SHA256"
echo "  FILE_LIST.txt → lista de arquivos"
echo
echo "Para ver o conteúdo do .tar.gz:"
echo "  tar -tzf $ARCHIVE"
echo
echo "Para restaurar em outro dispositivo:"
echo "  tar -xzf $ARCHIVE -C ~/"
