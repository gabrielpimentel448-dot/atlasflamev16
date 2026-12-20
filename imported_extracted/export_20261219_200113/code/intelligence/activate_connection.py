"""
Atlas Flame — Ativador de Conexão
Procura o bridge, valida, ativa e executa um teste de fumaça (smoke test).
"""
import importlib.util, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SEARCH_PATHS = [
    ROOT / "atlasflame_bridge.py",
    Path.home() / "atlas_restore/codigos/atlasflame_bridge.py",
    Path.home() / "storage/downloads/atlasflame_bridge.py",
    Path.home() / "atlas_flame_v26/atlasflame_bridge.py",
]

SMOKE_CASES = [
    ("en", "Hello, world!", "Olá, mundo!"),
    ("es", "Buenos días.", "Bom dia."),
    ("ja", "こんにちは。", "Olá."),
    ("zh", "你好。", "Olá."),
]

def find_bridge():
    for cand in SEARCH_PATHS:
        if cand.exists():
            return cand
    return None

def load_bridge(path):
    spec = importlib.util.spec_from_file_location("atlasflame_bridge", str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "get_atlasflame_bridge"):
        raise RuntimeError("Módulo não expõe get_atlasflame_bridge()")
    return mod.get_atlasflame_bridge()

def activate():
    print("=" * 70)
    print("ATIVANDO CONEXÃO — ATLAS FLAME")
    print("=" * 70)

    path = find_bridge()
    if not path:
        print("✗ Bridge NÃO encontrado em nenhum caminho:")
        for p in SEARCH_PATHS:
            print(f"    - {p}")
        print("\nSTATUS: DESCONECTADO (reference_fallback ativo)")
        return {"connected": False, "reason": "bridge_not_found"}

    print(f"✓ Bridge encontrado: {path}")

    try:
        bridge = load_bridge(path)
    except Exception as exc:
        print(f"✗ Falha ao carregar bridge: {exc}")
        return {"connected": False, "reason": f"load_error: {exc}"}

    ready = bool(getattr(bridge, "ready", False))
    has_translate = hasattr(bridge, "translate_to_ptbr")
    print(f"  ready           : {ready}")
    print(f"  translate_to_ptbr: {has_translate}")

    if not ready:
        print("\n⚠ Bridge carregado mas NÃO está pronto (ready=False)")
        print("STATUS: DESCONECTADO")
        return {"connected": False, "reason": "bridge_not_ready"}

    if not has_translate:
        print("\n✗ Bridge não tem método translate_to_ptbr")
        return {"connected": False, "reason": "missing_translate"}

    # Smoke test
    print("\nExecutando smoke test:")
    passed = 0
    failed = 0
    for lang, src, expected in SMOKE_CASES:
        t0 = time.perf_counter()
        try:
            out = bridge.translate_to_ptbr(src, src_lang=lang)
            hyp = out.get("translated_text", "")
            engine = out.get("engine", "bridge")
            ms = round((time.perf_counter() - t0) * 1000.0, 3)
            ok = hyp.strip().lower() == expected.strip().lower()
            status = "✓" if ok else "✗"
            print(f"  {status} [{lang}] {ms:6.2f}ms | {hyp[:50] or '(vazio)'}")
            passed += ok
            failed += (not ok)
        except Exception as exc:
            ms = round((time.perf_counter() - t0) * 1000.0, 3)
            print(f"  ✗ [{lang}] {ms:6.2f}ms | ERRO: {exc}")
            failed += 1

    print("\n" + "=" * 70)
    print(f"Smoke test: {passed}/{len(SMOKE_CASES)} passaram, {failed} falharam")
    print("=" * 70)

    if failed == 0:
        print("STATUS: CONECTADO ✓")
        result = {"connected": True, "bridge_path": str(path), "smoke_passed": passed}
    else:
        print(f"STATUS: CONEXÃO PARCIAL ({failed} falhas no smoke test)")
        result = {"connected": True, "bridge_path": str(path), "smoke_passed": passed,
                  "smoke_failed": failed}

    # Salvar estado da conexão
    state_path = Path(__file__).resolve().parent / "connection_state.json"
    state_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nEstado salvo em: {state_path}")
    return result

if __name__ == "__main__":
    activate()
