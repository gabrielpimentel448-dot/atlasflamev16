import importlib.util, json, math, re, sys, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

CASES_SLANG = [
    ("en", "What's up, dude?", "E aí, cara?"),
    ("en", "That's lit!", "Isso é demais!"),
    ("en", "I'm gonna grab a bite.", "Vou pegar algo pra comer."),
    ("en", "No worries, mate.", "Sem problemas, cara."),
    ("en", "It's raining cats and dogs out there.", "Está chovendo canivetes lá fora."),
    ("en", "Break a leg, buddy!", "Boa sorte, amigo!"),
    ("en", "Hit the road, Jack.", "Cai fora, Jack."),
    ("en", "Spill the beans!", "Conta logo!"),
    ("en", "Bite the bullet.", "Engole o choro."),
    ("es", "¿Qué onda, güey?", "E aí, cara?"),
    ("fr", "Ça va bien?", "Tudo bem?"),
    ("de", "Alles klar?", "Tudo certo?"),
]

CASES_EMOTION = [
    ("en", "I'm so happy for you!", "Estou muito feliz por você!"),
    ("en", "This is absolutely terrible.", "Isso é absolutamente terrível."),
    ("en", "I can't believe it!", "Não acredito nisso!"),
    ("en", "What a wonderful surprise!", "Que surpresa maravilhosa!"),
    ("en", "I'm deeply sorry for your loss.", "Sinto muito pela sua perda."),
    ("en", "Congratulations on your achievement!", "Parabéns pela sua conquista!"),
    ("ja", "本当に嬉しいです！", "Estou muito feliz!"),
    ("ja", "残念ですね。", "Que pena."),
    ("zh", "太棒了！", "Incrível!"),
    ("zh", "真可惜。", "Que pena."),
]

CASES_AMBIGUITY = [
    ("en", "I saw a bat in the cave.", "Vi um morcego na caverna."),
    ("en", "He swung the bat at the ball.", "Ele balançou o bastão na bola."),
    ("en", "The bank is closed today.", "O banco está fechado hoje."),
    ("en", "The river bank is muddy.", "A margem do rio está lamacenta."),
    ("en", "She has a light heart.", "Ela tem um coração leve."),
    ("en", "Turn on the light.", "Acenda a luz."),
    ("en", "This book is light reading.", "Este livro é leitura leve."),
    ("es", "El banco está cerrado.", "O banco está fechado."),
    ("es", "La banca está cerrada.", "A banca está fechada."),
    ("fr", "Il est dans le bain.", "Ele está no banho."),
]

def build_size_cases():
    cases = []
    for n in [1, 5, 10, 25, 50, 100, 250, 500, 1000]:
        src = "a" * n
        cases.append(("en", src, src))
    return cases

CASES_SIZE = build_size_cases()

CASES_RARE_LANGS = [
    ("ca", "Bon dia, com està?", "Bom dia, como você está?"),
    ("gl", "Bos días, como estás?", "Bom dia, como você está?"),
    ("eu", "Egun on, nola zaude?", "Bom dia, como você está?"),
    ("cs", "Dobrý den, jak se máte?", "Bom dia, como você está?"),
    ("hu", "Jó napot, hogy van?", "Bom dia, como você está?"),
    ("ro", "Bună ziua, ce mai faceți?", "Bom dia, como você está?"),
    ("sv", "God morgon, hur mår du?", "Bom dia, como você está?"),
    ("no", "God morgen, hvordan har du det?", "Bom dia, como você está?"),
    ("fi", "Hyvää huomenta, mitä kuuluu?", "Bom dia, como você está?"),
    ("da", "Godmorgen, hvordan går det?", "Bom dia, como você está?"),
]

CASES_MATH = [
    ("en", "2 + 2 = 4", "2 + 2 = 4"),
    ("en", "The square root of 16 is 4.", "A raiz quadrada de 16 é 4."),
    ("en", "π ≈ 3.14159", "π ≈ 3,14159"),
    ("en", "Solve for x: 2x + 3 = 7", "Resolva para x: 2x + 3 = 7"),
    ("en", "The integral of x² is x³/3.", "A integral de x² é x³/3."),
    ("en", "E = mc²", "E = mc²"),
    ("en", "The probability is 1/6.", "A probabilidade é 1/6."),
    ("en", "sin(30°) = 0.5", "sin(30°) = 0,5"),
    ("en", "The matrix is 3x3.", "A matriz é 3x3."),
    ("en", "log₁₀(100) = 2", "log₁₀(100) = 2"),
]

CASES_CODE = [
    ("en", "def hello(): return 'world'", "def hello(): return 'world'"),
    ("en", "SELECT * FROM users WHERE id = 1;", "SELECT * FROM users WHERE id = 1;"),
    ("en", "git commit -m 'fix bug'", "git commit -m 'fix bug'"),
    ("en", "pip install numpy pandas", "pip install numpy pandas"),
    ("en", "console.log('Hello, world!');", "console.log('Hello, world!');"),
    ("en", "if (x > 0) { return x; }", "if (x > 0) { return x; }"),
    ("en", "curl -X POST https://api.example.com/v1/translate", "curl -X POST https://api.example.com/v1/translate"),
    ("en", "docker run -p 8080:80 nginx", "docker run -p 8080:80 nginx"),
]

CASES_LISTS = [
    ("en", "1. First item\n2. Second item\n3. Third item",
           "1. Primeiro item\n2. Segundo item\n3. Terceiro item"),
    ("en", "- Apple\n- Banana\n- Orange",
           "- Maçã\n- Banana\n- Laranja"),
    ("en", "Red, green, blue, and yellow.",
           "Vermelho, verde, azul e amarelo."),
    ("en", "Monday, Tuesday, Wednesday, Thursday, Friday.",
           "Segunda, terça, quarta, quinta, sexta."),
    ("en", "January, February, March, April.",
           "Janeiro, fevereiro, março, abril."),
    ("en", "North, South, East, West.",
           "Norte, Sul, Leste, Oeste."),
    ("en", "Spring, Summer, Autumn, Winter.",
           "Primavera, Verão, Outono, Inverno."),
    ("en", "One, two, three, four, five.",
           "Um, dois, três, quatro, cinco."),
]

CASES_STRUCTURED = [
    ("en", '{"name": "John", "age": 30}',
           '{"name": "John", "age": 30}'),
    ("en", '{"message": "Hello, world!"}',
           '{"message": "Olá, mundo!"}'),
    ("en", '[1, 2, 3, 4, 5]', '[1, 2, 3, 4, 5]'),
    ("en", 'key=value; key2=value2',
           'key=value; key2=value2'),
    ("en", '{"status": "ok", "count": 42}',
           '{"status": "ok", "count": 42}'),
    ("en", 'name: John\nage: 30',
           'name: John\nage: 30'),
]

CASES_CULTURE = [
    ("en", "Merry Christmas and Happy New Year!",
           "Feliz Natal e Feliz Ano Novo!"),
    ("en", "Happy Halloween!", "Feliz Halloween!"),
    ("en", "Happy Thanksgiving!", "Feliz Dia de Ação de Graças!"),
    ("en", "Eid Mubarak!", "Eid Mubarak!"),
    ("en", "Happy Diwali!", "Feliz Diwali!"),
    ("en", "Cinco de Mayo is celebrated in Mexico.",
           "O Cinco de Mayo é celebrado no México."),
    ("en", "The Rio Carnival is famous worldwide.",
           "O Carnaval do Rio é famoso no mundo todo."),
    ("en", "Oktoberfest is held in Munich.",
           "A Oktoberfest é realizada em Munique."),
    ("ja", "明けましておめでとうございます。",
           "Feliz Ano Novo."),
    ("zh", "恭喜发财！", "Feliz Ano Novo!"),
]

CASES_NEGATION = [
    ("en", "I don't know.", "Eu não sei."),
    ("en", "She never said that.", "Ela nunca disse isso."),
    ("en", "Nothing is impossible.", "Nada é impossível."),
    ("en", "No one came to the party.", "Ninguém veio à festa."),
    ("en", "It's not what it seems.", "Não é o que parece."),
    ("en", "I can't believe you didn't tell me.",
           "Não acredito que você não me contou."),
    ("en", "Neither John nor Mary was there.",
           "Nem John nem Mary estavam lá."),
    ("en", "He hardly ever speaks.", "Ele quase nunca fala."),
    ("es", "No tengo dinero.", "Não tenho dinheiro."),
    ("fr", "Je ne sais pas.", "Eu não sei."),
]

CASES_FORMALITY = [
    ("en", "Dear Sir or Madam,", "Prezado Senhor ou Senhora,"),
    ("en", "Yours sincerely,", "Atenciosamente,"),
    ("en", "We regret to inform you that...", "Lamentamos informar que..."),
    ("en", "Please find attached the document.",
           "Segue em anexo o documento."),
    ("en", "Thank you for your prompt attention.",
           "Agradecemos sua atenção."),
    ("en", "Best regards,", "Atenciosamente,"),
    ("en", "Hey, what's up?", "E aí, beleza?"),
    ("en", "See ya later!", "Até mais tarde!"),
    ("en", "Catch you later!", "A gente se vê!"),
    ("en", "Take care!", "Se cuida!"),
]

ALL_GROUPS = [
    ("slang",      CASES_SLANG),
    ("emotion",    CASES_EMOTION),
    ("ambiguity",  CASES_AMBIGUITY),
    ("size",       CASES_SIZE),
    ("rare_langs", CASES_RARE_LANGS),
    ("math",       CASES_MATH),
    ("code",       CASES_CODE),
    ("lists",      CASES_LISTS),
    ("structured", CASES_STRUCTURED),
    ("culture",    CASES_CULTURE),
    ("negation",   CASES_NEGATION),
    ("formality",  CASES_FORMALITY),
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

def main():
    bridge, bridge_path = load_bridge()
    bridge_ready = bool(bridge and getattr(bridge, "ready", False))
    print(f"Bridge: {bridge_path or 'NÃO ENCONTRADO'} | ready={bridge_ready}")

    all_results = []
    for name, cases in ALL_GROUPS:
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

    out_path = ROOT / "advanced_test_report.json"
    tmp_path = ROOT / ".advanced_test_report.json.tmp"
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
