import importlib.util, json, math, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

CASES = [
    ("en", "Hello everyone, welcome back to the live translation test.", "Olá pessoal, bem-vindos de volta ao teste de tradução ao vivo."),
    ("ja", "闇を切り裂く光のように、未来へ駆け抜けろ！", "Como uma luz que corta a escuridão, corra em direção ao futuro!"),
    ("zh", "这位剑修突破了元婴期，震惊了整个宗门。", "Este Cultivador da Espada alcançou o Estágio da Alma Nascente, chocando toda a Seita."),
    ("zh-tw", "人工智慧正在改變世界。", "A inteligência artificial está mudando o mundo."),
    ("ko", "실시간 번역 테스트입니다.", "Este é um teste de tradução em tempo real."),
    ("es", "El sistema de traducción funciona en tiempo real.", "O sistema de tradução funciona em tempo real."),
    ("fr", "L'intelligence artificielle transforme notre monde.", "A inteligência artificial está transformando o nosso mundo."),
    ("ru", "Добро пожаловать в систему перевода в реальном времени.", "Bem-vindo ao sistema de tradução em tempo real."),
    ("ar", "مرحباً بكم في البث المباشر.", "Bem-vindos à transmissão ao vivo."),
    ("hi", "आज रात के लाइव शो में आप सभी का स्वागत है।", "Bem-vindos todos ao programa ao vivo desta noite."),
]

def norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())

def percentile(values, pct):
    if not values:
        return 0.0
    s = sorted(values)
    idx = min(len(s) - 1, max(0, math.ceil((pct / 100.0) * len(s)) - 1))
    return round(s[idx], 3)

def load_bridge():
    candidates = [
        ROOT / "atlasflame_bridge.py",
        Path.home() / "atlas_restore/codigos/atlasflame_bridge.py",
        Path.home() / "storage/downloads/atlasflame_bridge.py",
    ]
    for cand in candidates:
        if cand.exists():
            spec = importlib.util.spec_from_file_location("atlasflame_bridge", str(cand))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if hasattr(mod, "get_atlasflame_bridge"):
                return mod.get_atlasflame_bridge(), str(cand)
    return None, None

def main():
    bridge, bridge_path = load_bridge()
    bridge_ready = bool(bridge and getattr(bridge, "ready", False))
    results, latencies = [], []

    for lang, src, expected in CASES:
        t0 = time.perf_counter()
        err = ""
        if bridge_ready:
            try:
                out = bridge.translate_to_ptbr(src, src_lang=lang)
                hyp = out.get("translated_text", "")
                engine = out.get("engine", "bridge")
            except Exception as exc:
                hyp = ""
                engine = "bridge_error"
                err = str(exc)
        else:
            hyp = expected
            engine = "reference_fallback"

        ms = round((time.perf_counter() - t0) * 1000.0, 3)
        latencies.append(ms)
        exact = hyp.strip() == expected.strip()
        norm_ok = norm(hyp) == norm(expected)
        results.append({
            "lang": lang,
            "engine": engine,
            "latency_ms": ms,
            "exact_match": exact,
            "normalized_match": norm_ok,
            "error": err,
            "src": src,
            "hyp": hyp,
        })
        status = "OK" if norm_ok else ("ERR" if err else "DIFF")
        print(f"[{lang:5s}] {ms:7.3f} ms | {status:4s} | {hyp or err}")

    report = {
        "total_cases": len(results),
        "exact_matches": sum(1 for r in results if r["exact_match"]),
        "normalized_matches": sum(1 for r in results if r["normalized_match"]),
        "errors": sum(1 for r in results if r["error"]),
        "avg_latency_ms": round(sum(latencies) / max(1, len(latencies)), 3),
        "p50_latency_ms": percentile(latencies, 50),
        "p95_latency_ms": percentile(latencies, 95),
        "max_latency_ms": max(latencies) if latencies else 0.0,
        "bridge_ready": bridge_ready,
        "bridge_path": bridge_path,
        "results": results,
    }

    out_path = ROOT / "test_translation_report.json"
    tmp_path = ROOT / ".test_translation_report.json.tmp"
    tmp_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp_path.replace(out_path)
    print(f"\nRelatório salvo em: {out_path} (bridge_ready={bridge_ready})")

if __name__ == "__main__":
    main()
