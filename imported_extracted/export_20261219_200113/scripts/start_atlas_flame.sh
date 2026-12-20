#!/data/data/com.termux/files/usr/bin/bash
# ═══════════════════════════════════════════════════════════════
# ATLAS FLAME — SCRIPT DE INICIAÇÃO (Termux)
# Abre o ambiente, ativa conexão, carrega inteligência e roda testes
# ═══════════════════════════════════════════════════════════════
set -e

ROOT="$HOME/atlas_flame_v26"
INTEL="$ROOT/intelligence"

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║           ATLAS FLAME — INICIAÇÃO COMPLETA                    ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo "Data: $(date)"
echo "Diretório: $ROOT"
echo

# ── 1) Verificar estrutura ─────────────────────────────────────
echo "[1/6] Verificando estrutura de arquivos..."
if [ ! -d "$ROOT" ]; then
    echo "  ✗ Diretório $ROOT não existe. Criando..."
    mkdir -p "$ROOT" "$INTEL"
fi

# ── 2) Listar arquivos salvos ──────────────────────────────────
echo
echo "[2/6] Arquivos salvos em $ROOT:"
find "$ROOT" -maxdepth 2 -type f \( -name "*.py" -o -name "*.json" -o -name "*.sh" \) 2>/dev/null | sort | while read -r f; do
    size=$(stat -c%s "$f" 2>/dev/null || echo 0)
    printf "  %-60s %8s bytes\n" "${f#$ROOT/}" "$size"
done

# ── 3) Ativar conexão com o bridge ─────────────────────────────
echo
echo "[3/6] Ativando conexão com o bridge..."
if [ -f "$INTEL/activate_connection.py" ]; then
    python3 "$INTEL/activate_connection.py" || echo "  ⚠ Falha ao ativar conexão (continuando)"
else
    echo "  ⚠ activate_connection.py não encontrado"
fi

# ── 4) Carregar arquivo de inteligência ────────────────────────
echo
echo "[4/6] Carregando arquivo de inteligência..."
if [ -f "$INTEL/atlas_flame_intelligence.py" ]; then
    python3 "$INTEL/atlas_flame_intelligence.py" || echo "  ⚠ Falha ao carregar inteligência"
else
    echo "  ⚠ atlas_flame_intelligence.py não encontrado"
fi

# ── 5) Executar todos os testes salvos ─────────────────────────
echo
echo "[5/6] Executando TODOS os testes salvos..."
TESTS=(
    "run_translation_tests.py"
    "run_extended_tests.py"
    "run_stress_tests.py"
    "run_advanced_tests.py"
    "run_300_english_tests.py"
    "run_800_multilang_tests.py"
)

for t in "${TESTS[@]}"; do
    if [ -f "$ROOT/$t" ]; then
        echo
        echo "  ▶ Executando $t ..."
        python3 "$ROOT/$t" || echo "  ⚠ $t falhou (continuando)"
    else
        echo "  ⚠ $t não encontrado — pulando"
    fi
done

# ── 6) Consolidar relatórios ───────────────────────────────────
echo
echo "[6/6] Consolidando relatórios..."
python3 - <<'PYEOF'
import json, glob
from pathlib import Path

root = Path.home() / "atlas_flame_v26"
reports = sorted(root.glob("*_report.json"))

summary = {"total_reports": len(reports), "reports": []}
grand_total = 0
grand_ok = 0
grand_err = 0

print(f"  {'Relatório':45s} {'Casos':>7s} {'OK':>7s} {'Erros':>6s} {'p95(ms)':>9s}")
print("  " + "-" * 78)
for rp in reports:
    try:
        r = json.loads(rp.read_text(encoding="utf-8"))
        total = r.get("total_cases", 0)
        ok = r.get("normalized_matches", 0)
        err = r.get("errors", 0)
        p95 = r.get("p95_latency_ms", 0)
        grand_total += total
        grand_ok += ok
        grand_err += err
        print(f"  {rp.name:45s} {total:7d} {ok:7d} {err:6d} {p95:9.3f}")
        summary["reports"].append({
            "file": rp.name, "total": total, "ok": ok, "errors": err, "p95_ms": p95
        })
    except Exception as exc:
        print(f"  {rp.name:45s} ERRO: {exc}")

summary["grand_total"] = grand_total
summary["grand_ok"] = grand_ok
summary["grand_errors"] = grand_err
summary["generated_at"] = __import__("datetime").datetime.now(
    __import__("datetime").timezone.utc).isoformat()

out = root / "consolidated_summary.json"
out.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

print("  " + "-" * 78)
print(f"  {'TOTAL GERAL':45s} {grand_total:7d} {grand_ok:7d} {grand_err:6d}")
print(f"\n  ✓ Sumário consolidado salvo em: {out}")
PYEOF

echo
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                  ATLAS FLAME — PRONTA ✓                        ║"
echo "╚══════════════════════════════════════════════════════════════╝"
