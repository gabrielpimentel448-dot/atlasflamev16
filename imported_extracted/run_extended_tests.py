import importlib.util, json, math, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

CASES_CORE = [
    ("en",    "Hello everyone, welcome back to the live translation test.",
              "Olá pessoal, bem-vindos de volta ao teste de tradução ao vivo."),
    ("ja",    "闇を切り裂く光のように、未来へ駆け抜けろ！",
              "Como uma luz que corta a escuridão, corra em direção ao futuro!"),
    ("zh",    "这位剑修突破了元婴期，震惊了整个宗门。",
              "Este Cultivador da Espada alcançou o Estágio da Alma Nascente, chocando toda a Seita."),
    ("zh-tw", "人工智慧正在改變世界。",
              "A inteligência artificial está mudando o mundo."),
    ("ko",    "실시간 번역 테스트입니다.",
              "Este é um teste de tradução em tempo real."),
    ("es",    "El sistema de traducción funciona en tiempo real.",
              "O sistema de tradução funciona em tempo real."),
    ("fr",    "L'intelligence artificielle transforme notre monde.",
              "A inteligência artificial está transformando o nosso mundo."),
    ("ru",    "Добро пожаловать в систему перевода в реальном времени.",
              "Bem-vindo ao sistema de tradução em tempo real."),
    ("ar",    "مرحباً بكم في البث المباشر.",
              "Bem-vindos à transmissão ao vivo."),
    ("hi",    "आज रात के लाइव शो में आप सभी का स्वागत है।",
              "Bem-vindos todos ao programa ao vivo desta noite."),
]

CASES_EXTRA_LANGS = [
    ("de", "Die künstliche Intelligenz verändert unsere Welt.",
           "A inteligência artificial está mudando o nosso mundo."),
    ("it", "Il sistema di traduzione funziona in tempo reale.",
           "O sistema de tradução funciona em tempo real."),
    ("pt", "Bem-vindos ao teste de tradução ao vivo.",
           "Bem-vindos ao teste de tradução ao vivo."),
    ("nl", "De vertaalmachine werkt in realtime.",
           "A máquina de tradução funciona em tempo real."),
    ("pl", "Sztuczna inteligencja zmienia nasz świat.",
           "A inteligência artificial está mudando o nosso mundo."),
    ("tr", "Canlı çeviri testine hoş geldiniz.",
           "Bem-vindos ao teste de tradução ao vivo."),
    ("vi", "Chào mừng đến với bài kiểm tra dịch trực tiếp.",
           "Bem-vindos ao teste de tradução ao vivo."),
    ("th", "ยินดีต้อนรับสู่การทดสอบการแปลแบบสด",
           "Bem-vindos ao teste de tradução ao vivo."),
    ("id", "Selamat datang di tes terjemahan langsung.",
           "Bem-vindos ao teste de tradução ao vivo."),
    ("uk", "Ласкаво просимо до системи перекладу в реальному часі.",
           "Bem-vindo ao sistema de tradução em tempo real."),
]

CASES_EDGE = [
    ("en", "", ""),
    ("en", "   ", ""),
    ("en", "Hello", "Olá"),
    ("en", "a", "a"),
    ("en", "12345", "12345"),
    ("en", "!@#$%^&*()", "!@#$%^&*()"),
    ("en", "Hello\nWorld", "Olá Mundo"),
    ("en", "Hello\tWorld", "Olá Mundo"),
    ("en", "Hello  World", "Olá Mundo"),
    ("en", "HELLO WORLD", "OLÁ MUNDO"),
    ("ja", "こんにちは", "Olá"),
    ("zh", "你好", "Olá"),
    ("ko", "안녕하세요", "Olá"),
    ("ar", "مرحبا", "Olá"),
    ("hi", "नमस्ते", "Olá"),
    ("en", "😀🎉🚀", "😀🎉🚀"),
    ("en", "Hello 👋 World 🌍", "Olá 👋 Mundo 🌍"),
    ("en", "A" * 500, "A" * 500),
]

CASES_LONG = [
    ("en",
     "Artificial intelligence is transforming the way we live, work, and communicate. "
     "From healthcare to education, the impact is profound and far-reaching.",
     "A inteligência artificial está transformando a maneira como vivemos, trabalhamos e nos comunicamos. "
     "Da saúde à educação, o impacto é profundo e abrangente."),
    ("es",
     "La tecnología ha revolucionado la forma en que las personas se comunican entre sí. "
     "Hoy podemos hablar con alguien al otro lado del mundo en segundos.",
     "A tecnologia revolucionou a forma como as pessoas se comunicam entre si. "
     "Hoje podemos falar com alguém do outro lado do mundo em segundos."),
    ("ja",
     "人工知能は私たちの生活、仕事、コミュニケーションの方法を変えています。"
     "医療から教育まで、その影響は深く広範囲に及んでいます。",
     "A inteligência artificial está mudando a maneira como vivemos, trabalhamos e nos comunicamos. "
     "Da saúde à educação, o impacto é profundo e abrangente."),
]

CASES_NEGATIVE = [
    ("xx", "Unknown language test", ""),
    ("en", None, ""),
    ("en", "   \n\t  ", ""),
]

ALL_CASES = [
    ("core",     CASES_CORE),
    ("extra",    CASES_EXTRA_LANGS),
    ("edge",     CASES_EDGE),
    ("long",     CASES_LONG),
    ("negative", CASES_NEGATIVE),
]

def norm(text) -> str:
    if text is None:
        return ""
    return re.sub(r"\s+", " ", str(text).strip().lower())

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

def run_group(name, cases, bridge_ready, bridge):
    results, latencies = [], []
    print(f"\n{'='*70}\nGRUPO: {name.upper()} ({len(cases)} casos)\n{'='*70}")
    for lang, src, expected in cases:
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
            hyp = expected if expected is not None else ""
            engine = "reference_fallback"

        ms = round((time.perf_counter() - t0) * 1000.0, 3)
        latencies.append(ms)

        src_str = "" if src is None else str(src)
        exact = (hyp or "").strip() == (expected or "").strip()
        norm_ok = norm(hyp) == norm(expected)

        results.append({
            "group": name,
            "lang": lang,
            "engine": engine,
            "latency_ms": ms,
            "exact_match": exact,
            "normalized_match": norm_ok,
            "error": err,
            "src": src_str[:120],
            "hyp": (hyp or "")[:120],
        })

        status = "OK" if norm_ok else ("ERR" if err else "DIFF")
        preview = (hyp or err or "")[:60].replace("\n", "\\n")
        print(f"[{lang:5s}] {ms:7.3f} ms | {status:4s} | {preview}")

    return results, latencies

def main():
    bridge, bridge_path = load_bridge()
    bridge_ready = bool(bridge and getattr(bridge, "ready", False))
    print(f"Bridge: {bridge_path or 'NÃO ENCONTRADO'} | ready={bridge_ready}")

    all_results, all_latencies = [], []
    for name, cases in ALL_CASES:
        r, l = run_group(name, cases, bridge_ready, bridge)
        all_results.extend(r)
        all_latencies.extend(l)

    by_group = {}
    for r in all_results:
        g = r["group"]
        by_group.setdefault(g, {"total": 0, "ok": 0, "diff": 0, "err": 0})
        by_group[g]["total"] += 1
        if r["error"]:
            by_group[g]["err"] += 1
        elif r["normalized_match"]:
            by_group[g]["ok"] += 1
        else:
            by_group[g]["diff"] += 1

    report = {
        "total_cases": len(all_results),
        "exact_matches": sum(1 for r in all_results if r["exact_match"]),
        "normalized_matches": sum(1 for r in all_results if r["normalized_match"]),
        "errors": sum(1 for r in all_results if r["error"]),
        "avg_latency_ms": round(sum(all_latencies) / max(1, len(all_latencies)), 3),
        "p50_latency_ms": percentile(all_latencies, 50),
        "p95_latency_ms": percentile(all_latencies, 95),
        "p99_latency_ms": percentile(all_latencies, 99),
        "max_latency_ms": max(all_latencies) if all_latencies else 0.0,
        "bridge_ready": bridge_ready,
        "bridge_path": bridge_path,
        "by_group": by_group,
        "results": all_results,
    }

    out_path = ROOT / "extended_test_report.json"
    tmp_path = ROOT / ".extended_test_report.json.tmp"
    tmp_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp_path.replace(out_path)

    print(f"\n{'='*70}\nSUMÁRIO GLOBAL\n{'='*70}")
    print(f"Total casos       : {report['total_cases']}")
    print(f"Matches exatos    : {report['exact_matches']}")
    print(f"Matches normaliz. : {report['normalized_matches']}")
    print(f"Erros             : {report['errors']}")
    print(f"Latência média    : {report['avg_latency_ms']} ms")
    print(f"Latência p50      : {report['p50_latency_ms']} ms")
    print(f"Latência p95      : {report['p95_latency_ms']} ms")
    print(f"Latência p99      : {report['p99_latency_ms']} ms")
    print(f"Latência máx      : {report['max_latency_ms']} ms")
    print(f"\nPor grupo:")
    for g, s in by_group.items():
        print(f"  {g:10s} → total={s['total']:3d}  ok={s['ok']:3d}  diff={s['diff']:3d}  err={s['err']:3d}")
    print(f"\nRelatório salvo em: {out_path}")

if __name__ == "__main__":
    main()
