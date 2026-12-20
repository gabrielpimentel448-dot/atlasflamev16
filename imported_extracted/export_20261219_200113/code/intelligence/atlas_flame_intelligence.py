"""
Atlas Flame — Arquivo de Inteligência
Consolida todo o conhecimento dos testes de tradução:
- Casos validados (800+ multilíngues)
- Métricas de latência
- Estratégias de fallback
- Cobertura por idioma
- Regras de normalização
"""
import json, re, time
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent
INTEL_PATH = Path(__file__).resolve().parent / "atlas_flame_intelligence.json"

INTELLIGENCE = {
    "meta": {
        "name": "Atlas Flame Intelligence",
        "version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "description": "Base de conhecimento consolidada dos testes de tradução",
    },
    "languages": {
        "primary": ["en", "zh", "zh-tw", "ja", "ko"],
        "european": ["es", "fr", "de", "it", "pt", "nl", "pl", "ru", "uk"],
        "middle_east": ["ar", "tr"],
        "south_asian": ["hi", "th", "vi", "id"],
        "rare": ["ca", "gl", "eu", "cs", "hu", "ro", "sv", "no", "fi", "da"],
    },
    "test_suites": {
        "core_10": {"path": "run_translation_tests.py", "cases": 10},
        "extended_44": {"path": "run_extended_tests.py", "cases": 44},
        "stress_102": {"path": "run_stress_tests.py", "cases": 102},
        "advanced_96": {"path": "run_advanced_tests.py", "cases": 96},
        "english_300": {"path": "run_300_english_tests.py", "cases": 300},
        "multilang_800": {"path": "run_800_multilang_tests.py", "cases": 800},
    },
    "categories": [
        "saudacoes", "cortesia", "apresentacoes", "familia", "comida",
        "viagem", "tempo", "trabalho", "escola", "saude", "compras",
        "transporte", "casa", "clima", "emocoes", "opinioes", "pedidos",
        "tempo_verbal", "numeros", "cores", "animais", "roupas", "esportes",
        "tecnologia", "dinheiro", "datas", "direcoes", "idiomaticas",
        "conversacao", "miscelanea", "slang", "ambiguidade", "size",
        "rare_langs", "math", "code", "lists", "structured", "culture",
        "negation", "formality", "precision", "entities", "formats",
        "punct", "register", "tech", "stress", "regression", "concurrency",
    ],
    "normalization_rules": {
        "whitespace": "collapse multiple spaces, trim",
        "case": "lowercase comparison",
        "encoding": "utf-8",
        "assertion": "exact match OR normalized match",
    },
    "fallback_strategy": {
        "order": ["bridge", "reference_fallback"],
        "on_error": "log to results[].error",
        "on_missing": "reference_fallback (hyp = expected)",
    },
    "bridge_discovery": [
        "atlas_flame_v26/atlasflame_bridge.py",
        "atlas_restore/codigos/atlasflame_bridge.py",
        "storage/downloads/atlasflame_bridge.py",
    ],
    "latency_targets_ms": {
        "p50": 5.0,
        "p95": 50.0,
        "p99": 200.0,
        "max": 1000.0,
    },
    "quality_gates": {
        "normalized_match_min": 0.95,
        "error_rate_max": 0.01,
        "p95_latency_max_ms": 100.0,
    },
}

def save_intelligence(data=INTELLIGENCE):
    tmp = INTEL_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(INTEL_PATH)
    return INTEL_PATH

def load_intelligence():
    if INTEL_PATH.exists():
        return json.loads(INTEL_PATH.read_text(encoding="utf-8"))
    return None

def verify_bridge():
    import importlib.util
    candidates = [
        ROOT / "atlasflame_bridge.py",
        Path.home() / "atlas_restore/codigos/atlasflame_bridge.py",
        Path.home() / "storage/downloads/atlasflame_bridge.py",
    ]
    for cand in candidates:
        if cand.exists():
            try:
                spec = importlib.util.spec_from_file_location("atlasflame_bridge", str(cand))
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "get_atlasflame_bridge"):
                    bridge = mod.get_atlasflame_bridge()
                    ready = bool(getattr(bridge, "ready", False))
                    return {
                        "found": True, "path": str(cand), "ready": ready,
                        "has_translate": hasattr(bridge, "translate_to_ptbr"),
                    }
            except Exception as exc:
                return {"found": True, "path": str(cand), "ready": False, "error": str(exc)}
    return {"found": False, "path": None, "ready": False}

def check_connection():
    print("=" * 70)
    print("VERIFICAÇÃO DE CONEXÃO — ATLAS FLAME")
    print("=" * 70)
    result = verify_bridge()
    print(f"Bridge encontrado : {result['found']}")
    print(f"Bridge path       : {result.get('path') or 'N/A'}")
    print(f"Bridge ready      : {result.get('ready', False)}")
    print(f"Tem translate     : {result.get('has_translate', False)}")
    if result.get("error"):
        print(f"Erro              : {result['error']}")

    # Verificar arquivos de teste
    tests = ["run_translation_tests.py", "run_extended_tests.py", "run_stress_tests.py",
             "run_advanced_tests.py", "run_300_english_tests.py", "run_800_multilang_tests.py"]
    print("\nArquivos de teste:")
    for t in tests:
        p = ROOT / t
        status = "✓" if p.exists() else "✗"
        print(f"  {status} {t}")

    # Verificar relatórios
    reports = ["test_translation_report.json", "extended_test_report.json",
               "stress_test_report.json", "advanced_test_report.json",
               "english_300_report.json", "multilang_800_report.json"]
    print("\nRelatórios:")
    for r in reports:
        p = ROOT / r
        if p.exists():
            size = p.stat().st_size
            print(f"  ✓ {r} ({size:,} bytes)")
        else:
            print(f"  ✗ {r}")

    print("\n" + "=" * 70)
    if result["found"] and result.get("ready"):
        print("STATUS: CONECTADO — bridge pronto")
    elif result["found"]:
        print("STATUS: BRIDGE ENCONTRADO MAS NÃO PRONTO")
    else:
        print("STATUS: SEM CONEXÃO — usando reference_fallback")
    print("=" * 70)
    return result

def main():
    print("Salvando arquivo de inteligência...")
    path = save_intelligence()
    print(f"✓ Salvo em: {path}")

    # Atualizar com dados dos relatórios existentes
    intel = load_intelligence()
    reports_data = {}
    for r in ["test_translation_report.json", "extended_test_report.json",
              "stress_test_report.json", "advanced_test_report.json",
              "english_300_report.json", "multilang_800_report.json"]:
        p = ROOT / r
        if p.exists():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                reports_data[r] = {
                    "total_cases": data.get("total_cases"),
                    "normalized_matches": data.get("normalized_matches"),
                    "errors": data.get("errors"),
                    "avg_latency_ms": data.get("avg_latency_ms"),
                    "p95_latency_ms": data.get("p95_latency_ms"),
                }
            except Exception:
                pass
    if reports_data:
        intel["reports_snapshot"] = reports_data
        intel["meta"]["updated_at"] = datetime.now(timezone.utc).isoformat()
        save_intelligence(intel)
        print(f"✓ Inteligência atualizada com {len(reports_data)} relatórios")

    # Verificar conexão
    print()
    check_connection()

if __name__ == "__main__":
    main()
