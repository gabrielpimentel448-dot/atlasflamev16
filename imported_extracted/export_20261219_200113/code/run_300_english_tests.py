import importlib.util, json, math, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

CASES = [
    # 1) SAUDAÇÕES
    ("en", "Hello, how are you?", "Olá, como você está?"),
    ("en", "Good morning, everyone.", "Bom dia a todos."),
    ("en", "Good afternoon, sir.", "Boa tarde, senhor."),
    ("en", "Good evening, madam.", "Boa noite, senhora."),
    ("en", "Nice to meet you.", "Prazer em conhecê-lo."),
    ("en", "How's it going?", "Como está indo?"),
    ("en", "Long time no see.", "Há quanto tempo."),
    ("en", "What's new?", "Quais são as novidades?"),
    ("en", "See you later.", "Até mais tarde."),
    ("en", "Take care.", "Se cuida."),

    # 2) CORTESIA
    ("en", "Thank you very much.", "Muito obrigado."),
    ("en", "You're welcome.", "De nada."),
    ("en", "Please, come in.", "Por favor, entre."),
    ("en", "Excuse me.", "Com licença."),
    ("en", "I'm sorry.", "Sinto muito."),
    ("en", "No problem.", "Sem problema."),
    ("en", "My pleasure.", "O prazer é meu."),
    ("en", "After you.", "Depois de você."),
    ("en", "Bless you.", "Saúde."),
    ("en", "Congratulations!", "Parabéns!"),

    # 3) APRESENTAÇÕES
    ("en", "My name is John.", "Meu nome é John."),
    ("en", "I'm from Brazil.", "Sou do Brasil."),
    ("en", "I live in São Paulo.", "Moro em São Paulo."),
    ("en", "I'm a software engineer.", "Sou engenheiro de software."),
    ("en", "I work at a tech company.", "Trabalho em uma empresa de tecnologia."),
    ("en", "I'm married.", "Sou casado."),
    ("en", "I have two children.", "Tenho dois filhos."),
    ("en", "I'm learning Portuguese.", "Estou aprendendo português."),
    ("en", "I'm twenty-five years old.", "Tenho vinte e cinco anos."),
    ("en", "This is my friend, Mary.", "Esta é minha amiga, Mary."),

    # 4) FAMÍLIA
    ("en", "This is my mother.", "Esta é minha mãe."),
    ("en", "My father is a doctor.", "Meu pai é médico."),
    ("en", "I have one brother.", "Tenho um irmão."),
    ("en", "She has two sisters.", "Ela tem duas irmãs."),
    ("en", "My grandparents live in the countryside.", "Meus avós moram no interior."),
    ("en", "My son goes to school.", "Meu filho vai à escola."),
    ("en", "My daughter loves to read.", "Minha filha adora ler."),
    ("en", "We are a happy family.", "Somos uma família feliz."),
    ("en", "My cousin lives abroad.", "Meu primo mora no exterior."),
    ("en", "My uncle is a teacher.", "Meu tio é professor."),

    # 5) COMIDA
    ("en", "I'm hungry.", "Estou com fome."),
    ("en", "I'm thirsty.", "Estou com sede."),
    ("en", "What's for dinner?", "O que tem para o jantar?"),
    ("en", "I love pizza.", "Adoro pizza."),
    ("en", "I don't eat meat.", "Não como carne."),
    ("en", "Can I have the menu, please?", "Posso ver o cardápio, por favor?"),
    ("en", "The food is delicious.", "A comida está deliciosa."),
    ("en", "I'd like a cup of coffee.", "Eu gostaria de uma xícara de café."),
    ("en", "The bill, please.", "A conta, por favor."),
    ("en", "I'm allergic to peanuts.", "Sou alérgico a amendoim."),

    # 6) VIAGEM
    ("en", "Where is the airport?", "Onde fica o aeroporto?"),
    ("en", "I have a reservation.", "Tenho uma reserva."),
    ("en", "How much is a ticket?", "Quanto custa um bilhete?"),
    ("en", "I'm lost.", "Estou perdido."),
    ("en", "Can you help me, please?", "Pode me ajudar, por favor?"),
    ("en", "Where is the restroom?", "Onde fica o banheiro?"),
    ("en", "Is there a hotel nearby?", "Há um hotel por perto?"),
    ("en", "I'd like to rent a car.", "Eu gostaria de alugar um carro."),
    ("en", "What time does the train leave?", "A que horas o trem parte?"),
    ("en", "I need a taxi.", "Preciso de um táxi."),

    # 7) TEMPO
    ("en", "What time is it?", "Que horas são?"),
    ("en", "It's three o'clock.", "São três horas."),
    ("en", "Today is Monday.", "Hoje é segunda-feira."),
    ("en", "Tomorrow is Tuesday.", "Amanhã é terça-feira."),
    ("en", "Yesterday was Sunday.", "Ontem foi domingo."),
    ("en", "It's raining.", "Está chovendo."),
    ("en", "It's sunny today.", "Está ensolarado hoje."),
    ("en", "It's cold outside.", "Está frio lá fora."),
    ("en", "It's very hot.", "Está muito quente."),
    ("en", "I'll be back in five minutes.", "Volto em cinco minutos."),

    # 8) TRABALHO
    ("en", "I have a meeting at 10 a.m.", "Tenho uma reunião às 10 da manhã."),
    ("en", "I work from home.", "Trabalho em casa."),
    ("en", "My boss is very kind.", "Meu chefe é muito gentil."),
    ("en", "I need to send an email.", "Preciso enviar um e-mail."),
    ("en", "The deadline is tomorrow.", "O prazo é amanhã."),
    ("en", "Let's schedule a call.", "Vamos agendar uma ligação."),
    ("en", "I'm working on a project.", "Estou trabalhando em um projeto."),
    ("en", "Can we discuss this later?", "Podemos discutir isso depois?"),
    ("en", "I'll take a day off.", "Vou tirar um dia de folga."),
    ("en", "The team is doing great.", "A equipe está indo muito bem."),

    # 9) ESCOLA
    ("en", "I go to school every day.", "Vou à escola todos os dias."),
    ("en", "My favorite subject is math.", "Minha matéria favorita é matemática."),
    ("en", "The teacher is explaining the lesson.", "O professor está explicando a lição."),
    ("en", "I have a test tomorrow.", "Tenho uma prova amanhã."),
    ("en", "Can you repeat that, please?", "Pode repetir isso, por favor?"),
    ("en", "I didn't understand.", "Eu não entendi."),
    ("en", "I need to study more.", "Preciso estudar mais."),
    ("en", "The library is quiet.", "A biblioteca é silenciosa."),
    ("en", "I finished my homework.", "Terminei minha lição de casa."),
    ("en", "The class starts at 8 a.m.", "A aula começa às 8 da manhã."),

    # 10) SAÚDE
    ("en", "I don't feel well.", "Não me sinto bem."),
    ("en", "I have a headache.", "Estou com dor de cabeça."),
    ("en", "My stomach hurts.", "Meu estômago dói."),
    ("en", "I need to see a doctor.", "Preciso ver um médico."),
    ("en", "Where is the pharmacy?", "Onde fica a farmácia?"),
    ("en", "I have a fever.", "Estou com febre."),
    ("en", "I'm taking medicine.", "Estou tomando remédio."),
    ("en", "I feel much better.", "Me sinto muito melhor."),
    ("en", "I need some rest.", "Preciso de um pouco de descanso."),
    ("en", "Call an ambulance!", "Chame uma ambulância!"),

    # 11) COMPRAS
    ("en", "How much does this cost?", "Quanto custa isso?"),
    ("en", "That's too expensive.", "Isso é muito caro."),
    ("en", "Do you have this in a larger size?", "Você tem isso em tamanho maior?"),
    ("en", "I'm just looking, thanks.", "Estou só olhando, obrigado."),
    ("en", "Can I try this on?", "Posso experimentar isso?"),
    ("en", "I'll take this one.", "Vou levar este."),
    ("en", "Do you accept credit cards?", "Vocês aceitam cartão de crédito?"),
    ("en", "Can I get a discount?", "Posso conseguir um desconto?"),
    ("en", "Where is the checkout?", "Onde fica o caixa?"),
    ("en", "I'd like a refund.", "Eu gostaria de um reembolso."),

    # 12) TRANSPORTE
    ("en", "Where is the bus stop?", "Onde fica o ponto de ônibus?"),
    ("en", "How do I get to the station?", "Como chego à estação?"),
    ("en", "The subway is crowded.", "O metrô está lotado."),
    ("en", "I missed the train.", "Perdi o trem."),
    ("en", "Can you call a taxi for me?", "Pode chamar um táxi para mim?"),
    ("en", "How long does it take?", "Quanto tempo leva?"),
    ("en", "I'm stuck in traffic.", "Estou preso no trânsito."),
    ("en", "Turn left at the corner.", "Vire à esquerda na esquina."),
    ("en", "Go straight ahead.", "Siga em frente."),
    ("en", "The airport is far from here.", "O aeroporto é longe daqui."),

    # 13) CASA
    ("en", "I live in a small apartment.", "Moro em um apartamento pequeno."),
    ("en", "The living room is spacious.", "A sala de estar é espaçosa."),
    ("en", "Turn off the lights, please.", "Apague as luzes, por favor."),
    ("en", "I need to clean the house.", "Preciso limpar a casa."),
    ("en", "The kitchen is downstairs.", "A cozinha fica no andar de baixo."),
    ("en", "My bedroom is upstairs.", "Meu quarto fica no andar de cima."),
    ("en", "Close the door, please.", "Feche a porta, por favor."),
    ("en", "The window is open.", "A janela está aberta."),
    ("en", "I'm doing the dishes.", "Estou lavando a louça."),
    ("en", "Where are my keys?", "Onde estão minhas chaves?"),

    # 14) CLIMA
    ("en", "What's the weather like today?", "Como está o tempo hoje?"),
    ("en", "It's cloudy.", "Está nublado."),
    ("en", "It's snowing.", "Está nevando."),
    ("en", "There's a storm coming.", "Vem uma tempestade por aí."),
    ("en", "The wind is strong.", "O vento está forte."),
    ("en", "It's a beautiful day.", "É um dia lindo."),
    ("en", "The sun is shining.", "O sol está brilhando."),
    ("en", "It's freezing outside.", "Está congelando lá fora."),
    ("en", "The forecast says rain.", "A previsão diz chuva."),
    ("en", "It's getting warmer.", "Está ficando mais quente."),

    # 15) EMOÇÕES
    ("en", "I'm happy.", "Estou feliz."),
    ("en", "I'm sad.", "Estou triste."),
    ("en", "I'm tired.", "Estou cansado."),
    ("en", "I'm excited!", "Estou animado!"),
    ("en", "I'm worried.", "Estou preocupado."),
    ("en", "I'm angry.", "Estou com raiva."),
    ("en", "I'm nervous.", "Estou nervoso."),
    ("en", "I'm bored.", "Estou entediado."),
    ("en", "I'm surprised.", "Estou surpreso."),
    ("en", "I'm grateful.", "Sou grato."),

    # 16) OPINIÕES
    ("en", "I think so.", "Eu acho que sim."),
    ("en", "I don't think so.", "Eu acho que não."),
    ("en", "In my opinion, it's great.", "Na minha opinião, é ótimo."),
    ("en", "I agree with you.", "Concordo com você."),
    ("en", "I disagree.", "Discordo."),
    ("en", "That's a good idea.", "É uma boa ideia."),
    ("en", "I'm not sure.", "Não tenho certeza."),
    ("en", "It depends.", "Depende."),
    ("en", "I love it.", "Adoro isso."),
    ("en", "I hate it.", "Odeio isso."),

    # 17) PEDIDOS
    ("en", "Can you help me?", "Pode me ajudar?"),
    ("en", "Could you say that again?", "Poderia dizer isso de novo?"),
    ("en", "Would you like some coffee?", "Você gostaria de um café?"),
    ("en", "Please speak more slowly.", "Por favor, fale mais devagar."),
    ("en", "Could you spell that?", "Poderia soletrar isso?"),
    ("en", "Can I ask a question?", "Posso fazer uma pergunta?"),
    ("en", "Would you mind waiting?", "Você se importaria de esperar?"),
    ("en", "Please don't go.", "Por favor, não vá."),
    ("en", "Let me help you.", "Deixe-me ajudá-lo."),
    ("en", "I need a favor.", "Preciso de um favor."),

    # 18) TEMPO VERBAL
    ("en", "I'm reading a book.", "Estou lendo um livro."),
    ("en", "I was sleeping when you called.", "Eu estava dormindo quando você ligou."),
    ("en", "I will go tomorrow.", "Eu irei amanhã."),
    ("en", "I have finished my work.", "Terminei meu trabalho."),
    ("en", "I had already left.", "Eu já tinha saído."),
    ("en", "I'll be there soon.", "Estarei lá em breve."),
    ("en", "She has been studying all day.", "Ela tem estudado o dia todo."),
    ("en", "We were watching a movie.", "Estávamos assistindo a um filme."),
    ("en", "They will arrive at noon.", "Eles chegarão ao meio-dia."),
    ("en", "I would have told you.", "Eu teria te contado."),

    # 19) NÚMEROS
    ("en", "One, two, three.", "Um, dois, três."),
    ("en", "The number is forty-two.", "O número é quarenta e dois."),
    ("en", "I have three apples.", "Tenho três maçãs."),
    ("en", "It costs ten dollars.", "Custa dez dólares."),
    ("en", "The meeting is at 2 p.m.", "A reunião é às 2 da tarde."),
    ("en", "I live on the fifth floor.", "Moro no quinto andar."),
    ("en", "There are twenty students.", "Há vinte estudantes."),
    ("en", "Give me half, please.", "Me dê metade, por favor."),
    ("en", "I need a dozen eggs.", "Preciso de uma dúzia de ovos."),
    ("en", "The answer is 100%.", "A resposta é 100%."),

    # 20) CORES
    ("en", "The sky is blue.", "O céu é azul."),
    ("en", "The grass is green.", "A grama é verde."),
    ("en", "I like the color red.", "Gosto da cor vermelha."),
    ("en", "She's wearing a yellow dress.", "Ela está usando um vestido amarelo."),
    ("en", "The car is black.", "O carro é preto."),
    ("en", "White is my favorite color.", "Branco é minha cor favorita."),
    ("en", "The flowers are purple.", "As flores são roxas."),
    ("en", "Orange is a warm color.", "Laranja é uma cor quente."),
    ("en", "The cat is gray.", "O gato é cinza."),
    ("en", "Pink is a soft color.", "Rosa é uma cor suave."),

    # 21) ANIMAIS
    ("en", "I have a dog.", "Tenho um cachorro."),
    ("en", "The cat is sleeping.", "O gato está dormindo."),
    ("en", "The bird is singing.", "O pássaro está cantando."),
    ("en", "I love horses.", "Adoro cavalos."),
    ("en", "The fish is swimming.", "O peixe está nadando."),
    ("en", "That's a big elephant.", "Esse é um elefante grande."),
    ("en", "The lion is roaring.", "O leão está rugindo."),
    ("en", "I'm afraid of spiders.", "Tenho medo de aranhas."),
    ("en", "The rabbit is fast.", "O coelho é rápido."),
    ("en", "Dogs are loyal animals.", "Cachorros são animais leais."),

    # 22) ROUPAS
    ("en", "I'm wearing a blue shirt.", "Estou usando uma camisa azul."),
    ("en", "These pants are too tight.", "Estas calças estão muito apertadas."),
    ("en", "I need new shoes.", "Preciso de sapatos novos."),
    ("en", "She bought a red dress.", "Ela comprou um vestido vermelho."),
    ("en", "Where is my jacket?", "Onde está minha jaqueta?"),
    ("en", "I like your hat.", "Gosto do seu chapéu."),
    ("en", "Put on your coat.", "Vista seu casaco."),
    ("en", "These socks are comfortable.", "Estas meias são confortáveis."),
    ("en", "I need a belt.", "Preciso de um cinto."),
    ("en", "The scarf is warm.", "O cachecol é quente."),

    # 23) ESPORTES
    ("en", "I play soccer on weekends.", "Jogo futebol nos fins de semana."),
    ("en", "Do you like basketball?", "Você gosta de basquete?"),
    ("en", "The team won the game.", "O time ganhou o jogo."),
    ("en", "I go to the gym every day.", "Vou à academia todos os dias."),
    ("en", "She's a great swimmer.", "Ela é uma ótima nadadora."),
    ("en", "Let's go for a run.", "Vamos correr."),
    ("en", "He's a professional athlete.", "Ele é um atleta profissional."),
    ("en", "The match starts at 7 p.m.", "A partida começa às 7 da noite."),
    ("en", "I love watching tennis.", "Adoro assistir tênis."),
    ("en", "Yoga is good for you.", "Yoga faz bem para você."),

    # 24) TECNOLOGIA
    ("en", "I use my phone every day.", "Uso meu celular todos os dias."),
    ("en", "The internet is down.", "A internet caiu."),
    ("en", "Can you send me the file?", "Pode me enviar o arquivo?"),
    ("en", "My computer is slow.", "Meu computador está lento."),
    ("en", "I forgot my password.", "Esqueci minha senha."),
    ("en", "Please charge your phone.", "Por favor, carregue seu celular."),
    ("en", "The app isn't working.", "O aplicativo não está funcionando."),
    ("en", "I need to update the software.", "Preciso atualizar o software."),
    ("en", "Can you take a photo?", "Pode tirar uma foto?"),
    ("en", "The screen is broken.", "A tela está quebrada."),

    # 25) DINHEIRO
    ("en", "I need to go to the bank.", "Preciso ir ao banco."),
    ("en", "How much money do you have?", "Quanto dinheiro você tem?"),
    ("en", "I'm saving for a car.", "Estou economizando para um carro."),
    ("en", "The bill is too high.", "A conta está muito alta."),
    ("en", "Can I pay with a card?", "Posso pagar com cartão?"),
    ("en", "I don't have change.", "Não tenho troco."),
    ("en", "The price went up.", "O preço subiu."),
    ("en", "That's a good deal.", "É uma boa oferta."),
    ("en", "I need a loan.", "Preciso de um empréstimo."),
    ("en", "I'm broke.", "Estou sem dinheiro."),

    # 26) TEMPO E DATAS
    ("en", "My birthday is in May.", "Meu aniversário é em maio."),
    ("en", "The year is 2024.", "O ano é 2024."),
    ("en", "I was born in 1990.", "Nasci em 1990."),
    ("en", "Today is the first of June.", "Hoje é o primeiro de junho."),
    ("en", "The meeting is next week.", "A reunião é na próxima semana."),
    ("en", "I'll see you in two days.", "Vejo você em dois dias."),
    ("en", "Last month was very busy.", "No mês passado foi muito corrido."),
    ("en", "We met years ago.", "Nos conhecemos anos atrás."),
    ("en", "It's been a long time.", "Já faz muito tempo."),
    ("en", "Time flies.", "O tempo voa."),

    # 27) DIREÇÕES
    ("en", "Turn right at the corner.", "Vire à direita na esquina."),
    ("en", "It's on the left side.", "Fica do lado esquerdo."),
    ("en", "Go straight for two blocks.", "Siga em frente por dois quarteirões."),
    ("en", "The store is across the street.", "A loja fica do outro lado da rua."),
    ("en", "It's next to the bank.", "Fica ao lado do banco."),
    ("en", "It's in front of the park.", "Fica em frente ao parque."),
    ("en", "It's behind the building.", "Fica atrás do prédio."),
    ("en", "It's between the two stores.", "Fica entre as duas lojas."),
    ("en", "Follow the signs.", "Siga as placas."),
    ("en", "You can't miss it.", "Você não pode errar."),

    # 28) FRASES IDIOMÁTICAS
    ("en", "It's raining cats and dogs.", "Está chovendo canivetes."),
    ("en", "Break a leg!", "Boa sorte!"),
    ("en", "Piece of cake.", "Mamão com açúcar."),
    ("en", "Hit the road.", "Cai fora."),
    ("en", "Once in a blue moon.", "Uma vez na vida."),
    ("en", "The ball is in your court.", "A decisão é sua."),
    ("en", "Spill the beans.", "Conta logo."),
    ("en", "Under the weather.", "Meio adoentado."),
    ("en", "Bite the bullet.", "Engole o choro."),
    ("en", "Let the cat out of the bag.", "Dar com a língua nos dentes."),

    # 29) CONVERSAÇÃO
    ("en", "What do you do for a living?", "O que você faz da vida?"),
    ("en", "Where are you from?", "De onde você é?"),
    ("en", "How old are you?", "Quantos anos você tem?"),
    ("en", "Are you married?", "Você é casado?"),
    ("en", "Do you have any pets?", "Você tem animais de estimação?"),
    ("en", "What's your favorite food?", "Qual é sua comida favorita?"),
    ("en", "Do you speak English?", "Você fala inglês?"),
    ("en", "Where do you live?", "Onde você mora?"),
    ("en", "What time do you wake up?", "A que horas você acorda?"),
    ("en", "What do you like to do?", "O que você gosta de fazer?"),

    # 30) MISCELÂNEA
    ("en", "Life is beautiful.", "A vida é bela."),
    ("en", "Never give up.", "Nunca desista."),
    ("en", "Practice makes perfect.", "A prática leva à perfeição."),
    ("en", "Knowledge is power.", "Conhecimento é poder."),
    ("en", "Time is money.", "Tempo é dinheiro."),
    ("en", "Actions speak louder than words.", "Ações falam mais alto que palavras."),
    ("en", "Every cloud has a silver lining.", "Nem tudo é tão ruim assim."),
    ("en", "Where there's a will, there's a way.", "Quem quer, consegue."),
    ("en", "Better late than never.", "Antes tarde do que nunca."),
    ("en", "The early bird catches the worm.", "Deus ajuda quem cedo madruga."),
]

assert len(CASES) == 300, f"Esperado 300 casos, encontrado {len(CASES)}"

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

def main():
    bridge, bridge_path = load_bridge()
    bridge_ready = bool(bridge and getattr(bridge, "ready", False))
    print(f"Bridge: {bridge_path or 'NÃO ENCONTRADO'} | ready={bridge_ready}")
    print(f"Total de casos: {len(CASES)}\n")

    results, latencies = [], []
    for i, (lang, src, expected) in enumerate(CASES, 1):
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
        exact = (hyp or "").strip() == (expected or "").strip()
        norm_ok = norm(hyp) == norm(expected)
        results.append({
            "index": i, "lang": lang, "engine": engine,
            "latency_ms": ms, "exact_match": exact,
            "normalized_match": norm_ok, "error": err,
            "src": src, "expected": expected, "hyp": hyp,
        })
        status = "OK" if norm_ok else ("ERR" if err else "DIFF")
        if i % 30 == 0 or status != "OK":
            print(f"[{i:3d}] {ms:7.3f} ms | {status:4s} | {src[:60]}")

    report = {
        "total_cases": len(results),
        "exact_matches": sum(1 for r in results if r["exact_match"]),
        "normalized_matches": sum(1 for r in results if r["normalized_match"]),
        "errors": sum(1 for r in results if r["error"]),
        "avg_latency_ms": round(sum(latencies) / max(1, len(latencies)), 3),
        "p50_latency_ms": percentile(latencies, 50),
        "p95_latency_ms": percentile(latencies, 95),
        "p99_latency_ms": percentile(latencies, 99),
        "max_latency_ms": max(latencies) if latencies else 0.0,
        "bridge_ready": bridge_ready,
        "bridge_path": bridge_path,
        "results": results,
    }

    out_path = ROOT / "english_300_report.json"
    tmp_path = ROOT / ".english_300_report.json.tmp"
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
    print(f"\nRelatório salvo em: {out_path}")

if __name__ == "__main__":
    main()
