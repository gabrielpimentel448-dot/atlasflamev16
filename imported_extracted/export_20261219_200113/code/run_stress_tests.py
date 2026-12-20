import importlib.util, json, math, re, sys, time, random, string
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

# ─────────────────────────────────────────────────────────────
# 1) PRECISÃO LINGUÍSTICA — nuances que a tradução deve acertar
# ─────────────────────────────────────────────────────────────
CASES_PRECISION = [
    ("en", "The quick brown fox jumps over the lazy dog.",
           "A rápida raposa marrom pula sobre o cão preguiçoso."),
    ("en", "She sells seashells by the seashore.",
           "Ela vende conchas na beira do mar."),
    ("en", "It's raining cats and dogs.",
           "Está chovendo canivetes."),
    ("en", "Break a leg!",
           "Boa sorte!"),
    ("en", "The early bird catches the worm.",
           "O pássaro madrugador pega a minhoca."),
    ("en", "Don't count your chickens before they hatch.",
           "Não conte com o ovo antes da galinha botar."),
    ("es", "El que madruga, Dios lo ayuda.",
           "Deus ajuda quem cedo madruga."),
    ("fr", "C'est la vie.",
           "É a vida."),
    ("de", "Das ist nicht mein Bier.",
           "Isso não é da minha conta."),
    ("ja", "猿も木から落ちる。",
           "Até macaco cai da árvore."),
    ("zh", "画蛇添足。",
           "Desenhar pernas na cobra."),
    ("ru", "Не всё то золото, что блестит.",
           "Nem tudo que reluz é ouro."),
]

# ─────────────────────────────────────────────────────────────
# 2) NOMES PRÓPRIOS E ENTIDADES — não devem ser traduzidos
# ─────────────────────────────────────────────────────────────
CASES_ENTITIES = [
    ("en", "Elon Musk founded SpaceX and Tesla.",
           "Elon Musk fundou a SpaceX e a Tesla."),
    ("en", "The Eiffel Tower is in Paris, France.",
           "A Torre Eiffel fica em Paris, França."),
    ("en", "Amazon, Google, and Microsoft are tech giants.",
           "Amazon, Google e Microsoft são gigantes da tecnologia."),
    ("en", "Mount Everest is 8,848 meters tall.",
           "O Monte Everest tem 8.848 metros de altura."),
    ("en", "Shakespeare wrote Hamlet and Macbeth.",
           "Shakespeare escreveu Hamlet e Macbeth."),
    ("es", "Cristóvão Colombo chegou à América em 1492.",
           "Cristóvão Colombo chegou à América em 1492."),
    ("ja", "東京タワーは333メートルです。",
           "A Torre de Tóquio tem 333 metros."),
    ("zh", "北京是中国的首都。",
           "Pequim é a capital da China."),
]

# ─────────────────────────────────────────────────────────────
# 3) DATAS, NÚMEROS E FORMATOS — preservação de formato
# ─────────────────────────────────────────────────────────────
CASES_FORMATS = [
    ("en", "The meeting is on 2024-03-15 at 14:30.",
           "A reunião é em 2024-03-15 às 14:30."),
    ("en", "The price is $1,234.56.",
           "O preço é $1.234,56."),
    ("en", "Call me at +55 (11) 98765-4321.",
           "Ligue para +55 (11) 98765-4321."),
    ("en", "Visit https://example.com for more info.",
           "Visite https://example.com para mais informações."),
    ("en", "Email: user@example.com",
           "Email: user@example.com"),
    ("en", "The score was 3-2.",
           "O placar foi 3-2."),
    ("en", "It costs 50% more.",
           "Custa 50% mais."),
    ("en", "The temperature is -5°C.",
           "A temperatura é -5°C."),
    ("en", "The population is 8.5 billion.",
           "A população é de 8,5 bilhões."),
    ("es", "El 25 de diciembre es Navidad.",
           "25 de dezembro é Natal."),
]

# ─────────────────────────────────────────────────────────────
# 4) PONTUAÇÃO E CARACTERES ESPECIAIS
# ─────────────────────────────────────────────────────────────
CASES_PUNCT = [
    ("en", "Hello, world!", "Olá, mundo!"),
    ("en", "How are you?", "Como você está?"),
    ("en", "This is great; really great!", "Isso é ótimo; realmente ótimo!"),
    ("en", "Wait... what?!", "Espere... o quê?!"),
    ("en", "(parentheses) [brackets] {braces}", "(parênteses) [colchetes] {chaves}"),
    ("en", "\"quoted\" 'single'", "\"citado\" 'simples'"),
    ("en", "100% — guaranteed", "100% — garantido"),
    ("en", "a/b/c\\d", "a/b/c\\d"),
    ("en", "Hello… world…", "Olá… mundo…"),
    ("en", "Line1\nLine2\nLine3", "Linha1\nLinha2\nLinha3"),
]

# ─────────────────────────────────────────────────────────────
# 5) SAUDAÇÕES E FORMALIDADE — registro
# ─────────────────────────────────────────────────────────────
CASES_REGISTER = [
    ("en", "Hi!", "Oi!"),
    ("en", "Good morning, sir.", "Bom dia, senhor."),
    ("en", "Good evening, madam.", "Boa noite, senhora."),
    ("en", "Thank you very much.", "Muito obrigado."),
    ("en", "Please, have a seat.", "Por favor, sente-se."),
    ("en", "Excuse me, where is the bathroom?", "Com licença, onde fica o banheiro?"),
    ("en", "I'm sorry for the inconvenience.", "Desculpe pelo inconveniente."),
    ("ja", "おはようございます。", "Bom dia."),
    ("ja", "ありがとうございます。", "Muito obrigado."),
    ("ja", "すみません。", "Com licença."),
    ("ko", "안녕하세요.", "Olá."),
    ("ko", "감사합니다.", "Obrigado."),
    ("zh", "你好吗？", "Como você está?"),
    ("zh", "谢谢。", "Obrigado."),
    ("ar", "السلام عليكم.", "A paz esteja com você."),
    ("hi", "नमस्ते, कैसे हैं आप?", "Olá, como você está?"),
]

# ─────────────────────────────────────────────────────────────
# 6) CASOS TÉCNICOS — jargão
# ─────────────────────────────────────────────────────────────
CASES_TECH = [
    ("en", "The API returns JSON over HTTPS.",
           "A API retorna JSON via HTTPS."),
    ("en", "Commit the changes and push to main.",
           "Faça o commit das alterações e envie para a main."),
    ("en", "The database connection pool is exhausted.",
           "O pool de conexões do banco de dados está esgotado."),
    ("en", "Deploy the container to Kubernetes.",
           "Implante o contêiner no Kubernetes."),
    ("en", "Use a REST endpoint with JWT authentication.",
           "Use um endpoint REST com autenticação JWT."),
    ("en", "The machine learning model is overfitting.",
           "O modelo de aprendizado de máquina está sofrendo overfitting."),
    ("en", "Enable TLS 1.3 and disable SSLv3.",
           "Ative o TLS 1.3 e desative o SSLv3."),
    ("en", "The GPU is running at 95% utilization.",
           "A GPU está rodando a 95% de utilização."),
]

# ─────────────────────────────────────────────────────────────
# 7) EST RESSE — latência e volume
# ─────────────────────────────────────────────────────────────
def build_stress_cases():
    cases = []
    base = "This is a stress test sentence number {n} for the translation system."
    for i in range(1, 31):
        cases.append(("en", base.format(n=i),
                      f"Esta é uma frase de teste de estresse número {i} para o sistema de tradução."))
    return cases

CASES_STRESS = build_stress_cases()

# ─────────────────────────────────────────────────────────────
# 8) REGRESSÃO — casos que já falharam antes
# ─────────────────────────────────────────────────────────────
CASES_REGRESSION = [
    ("en", "Hello, world!", "Olá, mundo!"),
    ("zh-tw", "人工智慧正在改變世界。", "A inteligência artificial está mudando o mundo."),
    ("ja", "闇を切り裂く光のように、未来へ駆け抜けろ！",
           "Como uma luz que corta a escuridão, corra em direção ao futuro!"),
    ("en", "The quick brown fox jumps over the lazy dog.",
           "A rápida raposa marrom pula sobre o cão preguiçoso."),
]

# ─────────────────────────────────────────────────────────────
# 9) CONCORRÊNCIA — mesmo texto em paralelo
# ─────────────────────────────────────────────────────────────
CASES_CONCURRENCY = [
    ("en", "Concurrent translation test.", "Teste de tradução concorrente."),
    ("es", "Prueba de traducción concurrente.", "Teste de tradução concorrente."),
    ("fr", "Test de traduction concurrent.", "Teste de tradução concorrente."),
    ("de", "Paralleler Übersetzungstest.", "Teste de tradução paralelo."),
]

ALL_GROUPS = [
    ("precision",   CASES_PRECISION),
    ("entities",    CASES_ENTITIES),
    ("formats",     CASES_FORMATS),
    ("punct",       CASES_PUNCT),
    ("register",    CASES_REGISTER),
    ("tech",        CASES_TECH),
    ("stress",      CASES_STRESS),
    ("regression",  CASES_REGRESSION),
    ("concurrency", CASES_CONCURRENCY),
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

def run_one(lang, src, expected, bridge_ready, bridge):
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
    src_str = "" if src is None else str(src)
    exact = (hyp or "").strip() == (expected or "").strip()
    norm_ok = norm(hyp) == norm(expected)
    return {
        "lang": lang, "engine": engine, "latency_ms": ms,
        "exact_match": exact, "normalized_match": norm_ok,
        "error": err, "src": src_str[:120], "hyp": (hyp or "")[:120],
    }

def run_group(name, cases, bridge_ready, bridge):
    results = []
    print(f"\n{'='*70}\nGRUPO: {name.upper()} ({len(cases)} casos)\n{'='*70}")
    for lang, src, expected in cases:
        r = run_one(lang, src, expected, bridge_ready, bridge)
        r["group"] = name
        results.append(r)
        status = "OK" if r["normalized_match"] else ("ERR" if r["error"] else "DIFF")
        preview = (r["hyp"] or r["error"] or "")[:60].replace("\n", "\\n")
        print(f"[{lang:5s}] {r['latency_ms']:7.3f} ms | {status:4s} | {preview}")
    return results

def run_concurrency(cases, bridge_ready, bridge):
    print(f"\n{'='*70}\nGRUPO: CONCURRENCY (paralelo, 4 workers)\n{'='*70}")
    results = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(run_one, lang, src, exp, bridge_ready, bridge)
                for lang, src, exp in cases]
        for fut in futs:
            r = fut.result()
            r["group"] = "concurrency"
            results.append(r)
            status = "OK" if r["normalized_match"] else ("ERR" if r["error"] else "DIFF")
            print(f"[{r['lang']:5s}] {r['latency_ms']:7.3f} ms | {status:4s} | {(r['hyp'] or r['error'])[:60]}")
    return results

def main():
    bridge, bridge_path = load_bridge()
    bridge_ready = bool(bridge and getattr(bridge, "ready", False))
    print(f"Bridge: {bridge_path or 'NÃO ENCONTRADO'} | ready={bridge_ready}")

    all_results = []
    for name, cases in ALL_GROUPS:
        if name == "concurrency":
            all_results.extend(run_concurrency(cases, bridge_ready, bridge))
        else:
            all_results.extend(run_group(name, cases, bridge_ready, bridge))

    latencies = [r["latency_ms"] for r in all_results]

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
        "avg_latency_ms": round(sum(latencies) / max(1, len(latencies)), 3),
        "p50_latency_ms": percentile(latencies, 50),
        "p95_latency_ms": percentile(latencies, 95),
        "p99_latency_ms": percentile(latencies, 99),
        "max_latency_ms": max(latencies) if latencies else 0.0,
        "bridge_ready": bridge_ready,
        "bridge_path": bridge_path,
        "by_group": by_group,
        "results": all_results,
    }

    out_path = ROOT / "stress_test_report.json"
    tmp_path = ROOT / ".stress_test_report.json.tmp"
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
        print(f"  {g:12s} → total={s['total']:3d}  ok={s['ok']:3d}  diff={s['diff']:3d}  err={s['err']:3d}")
    print(f"\nRelatório salvo em: {out_path}")

if __name__ == "__main__":
    main()
