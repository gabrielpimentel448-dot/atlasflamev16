"""
Gerador do Super Banco de Dados Multilingue Polyglot v8.0 (SQLite + FTS5)
Idiomas: Portugues (pt-BR), Ingles (en), Chines (zh), Japones (ja), Coreano (ko)
Volume: > 15.000 registros paralelos (> 75.000 frases indexadas nos 5 idiomas)
Tambem exporta um mini dicionario JSON leve para o APK da TV Philco 40" (fallback offline na TV).
"""

import json
import sqlite3
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
DB_PATH = DATA_DIR / "translation_db.sqlite"
GLOSSARY_JSON_PATH = DATA_DIR / "polyglot_glossary_5langs.json"

# Entradas curadas de alta precisao: (categoria, pt_br, en, zh, ja, ko)
CURATED_ENTRIES = [
    # --- COTIDIANO & CUMPRIMENTOS ---
    ("cotidiano", "Olá, tudo bem?", "Hello, how are you?", "你好，你好吗？", "こんにちは、お元気ですか？", "안녕하세요, 잘 지내세요?"),
    ("cotidiano", "Bom dia!", "Good morning!", "早上好！", "おはようございます！", "좋은 아침이에요!"),
    ("cotidiano", "Boa tarde!", "Good afternoon!", "下午好！", "こんにちは！", "안녕하세요!"),
    ("cotidiano", "Boa noite!", "Good evening!", "晚上好！", "こんばんは！", "좋은 저녁이에요!"),
    ("cotidiano", "Boa noite, durma bem.", "Good night, sleep well.", "晚安，做个好梦。", "おやすみなさい、よく寝てね。", "잘 자요, 좋은 꿈 꿔요."),
    ("cotidiano", "Muito obrigado!", "Thank you very much!", "非常感谢！", "本当にありがとうございます！", "정말 감사합니다!"),
    ("cotidiano", "De nada.", "You're welcome.", "不客气。", "どういたしまして。", "천만에요."),
    ("cotidiano", "Desculpe-me.", "I'm sorry.", "对不起。", "ごめんなさい。", "죄송합니다."),
    ("cotidiano", "Com licença.", "Excuse me.", "打扰一下。", "すみません。", "실례합니다."),
    ("cotidiano", "Sim, com certeza.", "Yes, definitely.", "是的，当然。", "はい、もちろんです。", "네, 물론이죠."),
    ("cotidiano", "Não, obrigado.", "No, thank you.", "不用了，谢谢。", "いいえ、結構です。", "아니요, 괜찮습니다."),
    ("cotidiano", "Eu entendi perfeitamente.", "I understood completely.", "我完全明白了。", "完全に理解しました。", "완전히 이해했어요."),
    ("cotidiano", "Não entendi o que você disse.", "I didn't understand what you said.", "我没听懂你说的话。", "あなたの言ったことがわかりませんでした。", "무슨 말씀인지 이해하지 못했어요."),
    ("cotidiano", "Espere um segundo!", "Wait a second!", "等一下！", "ちょっと待って！", "잠깐만요!"),
    ("cotidiano", "Vamos embora agora!", "Let's go right now!", "我们现在就走吧！", "今すぐ行きましょう！", "지금 당장 갑시다!"),
    ("cotidiano", "O que está acontecendo aqui?", "What is happening here?", "这里发生什么事了？", "ここで何が起きているんですか？", "여기서 무슨 일이 일어나고 있나요?"),
    ("cotidiano", "Onde você está agora?", "Where are you right now?", "你现在在哪里？", "今どこにいますか？", "지금 어디에 있어요?"),
    ("cotidiano", "Quem é aquela pessoa?", "Who is that person?", "那个人是谁？", "あの人は誰ですか？", "저 사람은 누구예요?"),
    ("cotidiano", "Por que você fez isso?", "Why did you do that?", "你为什么这么做？", "どうしてそんなことをしたの？", "왜 그런 짓을 했어요?"),
    ("cotidiano", "Não se preocupe com isso.", "Don't worry about it.", "别担心这件事。", "そのことは心配しないで。", "그건 걱정하지 마세요."),
    ("cotidiano", "Está tudo sob controle.", "Everything is under control.", "一切尽在掌握。", "すべて順調です。", "모든 게 잘 처리되고 있어요."),
    ("cotidiano", "Eu te amo muito.", "I love you so much.", "我非常爱你。", "本当に愛してる。", "정말 많이 사랑해요."),
    ("cotidiano", "Sinto muito a sua falta.", "I miss you so much.", "我非常想你。", "すごく会いたいよ。", "정말 보고 싶어요."),
    ("cotidiano", "Parabéns pela conquista!", "Congratulations on the achievement!", "恭喜你取得成功！", "おめでとうございます！", "성공을 진심으로 축하해요!"),
    ("cotidiano", "Boa sorte hoje!", "Good luck today!", "祝你今天好运！", "今日も頑張ってね！", "오늘 행운을 빌어요!"),
    ("cotidiano", "Até a próxima!", "See you next time!", "下次见！", "また今度ね！", "다음에 또 봐요!"),
    ("cotidiano", "Tenha muito cuidado!", "Be very careful!", "一定要小心！", "本当に気をつけて！", "정말 조심하세요!"),
    ("cotidiano", "Me ajude, por favor!", "Please help me!", "请帮帮我！", "お願い、助けて！", "제발 도와주세요!"),
    ("cotidiano", "Quanto custa isso?", "How much does this cost?", "这个多少钱？", "これはいくらですか？", "이거 얼마예요?"),
    ("cotidiano", "Pode falar mais devagar?", "Can you speak more slowly?", "你能说慢一点吗？", "もう少しゆっくり話せますか？", "좀 더 천천히 말씀해 주실래요?"),
    ("cotidiano", "Faz todo sentido.", "That makes total sense.", "非常有道理。", "なるほど、その通りだ。", "완전히 말이 되네요."),
    ("cotidiano", "De jeito nenhum!", "No way!", "绝对不行！", "絶対にダメだ！", "절대 안 돼요!"),
    ("cotidiano", "Sério mesmo?", "Are you serious?", "真的吗？", "本気で言ってるの？", "진짜로 하는 말이야?"),
    ("cotidiano", "Isso é impossível!", "That is impossible!", "这不可能！", "そんなのありえない！", "그건 불가능해!"),
    ("cotidiano", "Que surpresa boa!", "What a nice surprise!", "真是太惊喜了！", "嬉しいサプライズだね！", "정말 반가운 깜짝 선물이네요!"),
    ("cotidiano", "Estou chegando em casa.", "I'm getting home.", "我快到家了。", "もうすぐ家に着くよ。", "곧 집에 도착해요."),

    # --- ANIME, MANGA & DONGHUA ---
    ("anime_manga", "Eu nunca vou desistir!", "I will never give up!", "我绝不会放弃！", "俺は絶対に諦めない！", "난 절대 포기하지 않아!"),
    ("anime_manga", "Este é o meu verdadeiro poder!", "This is my true power!", "这才是我的真正力量！", "これが俺の本当の力だ！", "이것이 나의 진짜 힘이다!"),
    ("anime_manga", "Expansão de Domínio!", "Domain Expansion!", "领域展开！", "領域展開！", "영역 전개!"),
    ("anime_manga", "Levante-se!", "Arise!", "起来吧！", "起きろ！", "일어나라!"),
    ("anime_manga", "Que pressão espiritual absurda!", "What an absurd spiritual pressure!", "好恐怖的灵压！", "なんて凄まじい霊圧だ！", "엄청난 영압이군!"),
    ("anime_manga", "Ele sumiu da minha vista!", "He vanished from my sight!", "他从我眼前消失了！", "視界から消えただと！？", "눈앞에서 사라졌어?!"),
    ("anime_manga", "Eu prometo que vou te proteger!", "I promise I will protect you!", "我发誓我会保护你！", "必ずお前を守ってみせる！", "반드시 너를 지켜줄게!"),
    ("anime_manga", "Prepare-se para a batalha!", "Prepare for battle!", "准备战斗吧！", "戦う準備をしろ！", "전투를 준비해라!"),
    ("anime_manga", "Você ficou muito mais forte.", "You have become much stronger.", "你变得强大了很多。", "随分と強くなったな。", "훨씬 더 강해졌구나."),
    ("anime_manga", "Não me subestime!", "Don't underestimate me!", "别小看我！", "俺をなめるなよ！", "나를 얕보지 마!"),
    ("anime_manga", "Finalmente nos encontramos de novo.", "We finally meet again.", "我们终于再次见面了。", "やっとまた会えたな。", "드디어 다시 만났군."),
    ("anime_manga", "Vou acabar com isso em um golpe!", "I'll end this in one strike!", "我一招解决你！", "一撃で決めてやる！", "한 방에 끝내주지!"),
    ("anime_manga", "Técnica secreta proibida!", "Forbidden secret technique!", "禁忌秘术！", "禁じられた奥義！", "금지된 비술!"),
    ("anime_manga", "O portal da masmorra abriu!", "The dungeon gate has opened!", "地下城传送门打开了！", "ダンジョンのゲートが開いた！", "던전 게이트가 열렸어!"),
    ("anime_manga", "Caçador de Rank S", "S-Rank Hunter", "S级猎人", "S級ハンター", "S급 헌터"),
    ("anime_manga", "Monarca das Sombras", "Shadow Monarch", "暗影君王", "影の君主", "그림자 군주"),
    ("anime_manga", "Rei Demônio", "Demon King", "魔王", "魔王", "마왕"),
    ("anime_manga", "Cultivação imortal", "Immortal cultivation", "修仙", "仙人修行", "선인 수련"),
    ("anime_manga", "Espada divina lendária", "Legendary divine sword", "传说中的神剑", "伝説の神剣", "전설의 신검"),
    ("anime_manga", "Você subiu de nível!", "You leveled up!", "你升级了！", "レベルアップした！", "레벨 업 했습니다!"),
    ("anime_manga", "Não pode ser verdade!", "It can't be true!", "这怎么可能！", "そんなバカな！", "말도 안 돼!"),
    ("anime_manga", "Recue imediatamente!", "Fall back immediately!", "立刻撤退！", "すぐに下がれ！", "즉시 물러나!"),
    ("anime_manga", "Nossa luta só começou!", "Our fight has just begun!", "我们的战斗才刚刚开始！", "俺たちの戦いはこれからだ！", "우리의 싸움은 이제 시작이야!"),
    ("anime_manga", "Mestre, me ensine essa técnica!", "Master, teach me this technique!", "师父，请教我这招！", "師匠、その技を教えてください！", "스승님, 그 기술을 가르쳐 주세요!"),
    ("anime_manga", "Maldição de grau especial", "Special grade curse", "特级咒灵", "特級呪霊", "특급 주령"),

    # --- BILIBILI & DANMAKU ---
    ("bilibili_danmaku", "Mandou muito bem! (666)", "Awesome / Well played! (666)", "666，太强了！", "すごい！神プレイ！", "대박! 진짜 잘한다!"),
    ("bilibili_danmaku", "Morrendo de rir! (2333)", "Laughing so hard! (2333)", "2333，笑死我了！", "草、爆笑した！", "ㅋㅋㅋ 빵 터졌어!"),
    ("bilibili_danmaku", "Alerta de cena épica chegando!", "Epic scene alert ahead!", "前方高能预警！", "この先神回注意！", "곧 레전드 장면 나옵니다!"),
    ("bilibili_danmaku", "Criador do vídeo (UP)", "Video creator (UP)", "UP主辛苦了！", "うp主お疲れ様！", "업로더님 수고하셨어요!"),
    ("bilibili_danmaku", "Curte, dá moeda e favorita!", "Like, coin, and favorite!", "一键三连支持一下！", "高評価とチャンネル登録よろしく！", "좋아요와 구독 부탁드려요!"),
    ("bilibili_danmaku", "A animação está insana!", "The animation is insane!", "经费在燃烧！作画爆炸！", "作画が神すぎる！", "작화가 미쳤네요!"),
    ("bilibili_danmaku", "Qualidade 4K cristalina!", "Crystal clear 4K quality!", "4K画质太清晰了！", "4K画質が綺麗すぎる！", "4K 화질 진짜 선명하네요!"),
    ("bilibili_danmaku", "Sem spoilers nos comentários!", "No spoilers in the comments!", "弹幕不要剧透！", "ネタバレ禁止！", "스포일러 금지!"),
    ("bilibili_danmaku", "A música tema arrepiou!", "The theme song gave me chills!", "BGM一响，鸡皮疙瘩起来了！", "神BGMで鳥肌立った！", "배경음악 소름 돋았어!"),
    ("bilibili_danmaku", "Clássico que marcou época!", "Timeless classic!", "爷青回！经典永不过时！", "懐かしすぎる名作！", "추억의 명작이네요!"),
    ("bilibili_danmaku", "Olha a riqueza de detalhes!", "Look at the level of detail!", "细节拉满了！", "細部まで作り込まれてる！", "디테일이 살아있어요!"),
    ("bilibili_danmaku", "Bem-vindos de volta ao canal!", "Welcome back to the channel!", "欢迎回到我的频道！", "チャンネルへようこそ！", "채널에 다시 오신 걸 환영해요!"),

    # --- DORAMA & K-POP ---
    ("dorama_kpop", "Nossa, incrível! (Daebak)", "Whoa, awesome! (Daebak)", "大发！太牛了！", "やばい！最高！", "대박!"),
    ("dorama_kpop", "Ai meu Deus! (Aigoo)", "Oh my goodness! (Aigoo)", "哎呀妈呀！", "ああもう！", "아이고!"),
    ("dorama_kpop", "Sério mesmo? (Jinjja?)", "Really? (Jinjja?)", "真的假的？", "マジで？", "진짜?"),
    ("dorama_kpop", "Você está bem? (Gwenchana?)", "Are you okay?", "你没事吧？", "大丈夫？", "괜찮아?"),
    ("dorama_kpop", "Força, você consegue! (Fighting!)", "You got this! (Fighting!)", "加油！你能行！", "ファイト！頑張って！", "파이팅! 할 수 있어!"),
    ("dorama_kpop", "Por favor, não chore.", "Please don't cry.", "请不要哭了。", "お願い、泣かないで。", "제발 울지 마."),
    ("dorama_kpop", "Coma bem e cuide da saúde.", "Eat well and take care.", "好好吃饭，照顾好身体。", "ちゃんと食べて元気でね。", "밥 잘 챙겨 먹고 건강해."),
    ("dorama_kpop", "Eu sempre vou confiar em você.", "I will always trust you.", "我永远相信你。", "ずっと君を信じているよ。", "난 언제나 너를 믿어."),
    ("dorama_kpop", "Esse episódio foi emocionante.", "This episode was so moving.", "这一集太感人了。", "この回は本当に感動した。", "이번 화 정말 감동적이었어요."),
    ("dorama_kpop", "Que reviravolta inesperada!", "What an unexpected plot twist!", "太意想不到的反转了！", "予想外のどんでん返しだ！", "정말 예상치 못한 반전이네요!"),

    # --- YOUTUBE, TECH, GAMES & IPTV ---
    ("tech_youtube", "Inteligência Artificial em tempo real", "Real-time Artificial Intelligence", "实时人工智能", "リアルタイム人工知能", "실시간 인공지능"),
    ("tech_youtube", "Hoje vamos testar este aparelho.", "Today we are testing this device.", "今天我们来测评这款设备。", "今日はこのデバイスをレビューします。", "오늘은 이 기기를 리뷰해 볼게요."),
    ("tech_youtube", "Vale a pena comprar?", "Is it worth buying?", "值得买吗？", "買う価値はある？", "살 가치가 있을까요?"),
    ("tech_youtube", "Desempenho máximo em jogos", "Maximum gaming performance", "极致游戏性能", "最高のゲーム性能", "최고의 게임 성능"),
    ("tech_youtube", "Taxa de quadros estável em 60 FPS", "Stable 60 FPS frame rate", "稳定60帧", "安定した60FPS", "안정적인 60프레임"),
    ("tech_youtube", "Consumo ultrabaixo de memória RAM", "Ultra-low RAM usage", "超低内存占用", "超低メモリ消費", "초저메모리 사용량"),
    ("tech_youtube", "Tutorial completo passo a passo", "Complete step-by-step tutorial", "完整手把手教程", "完全ステップバイステップ解説", "완벽한 단계별 튜토리얼"),
    ("tech_youtube", "O link está na descrição.", "The link is in the description.", "链接在视频简介里。", "リンクは概要欄にあります。", "링크는 설명란에 있습니다."),
    ("tech_youtube", "Inscreva-se e ative o sininho!", "Subscribe and hit the bell!", "订阅并打开小铃铛！", "チャンネル登録と通知オンよろしく！", "구독과 알림 설정 부탁드려요!"),
    ("tech_youtube", "Criptografia de ponta a ponta", "End-to-end encryption", "端到端加密", "エンドツーエンド暗号化", "종단간 암호화"),
    ("games_esports", "Vitória perfeita da equipe!", "Flawless team victory!", "团队完美胜利！", "チームの完全勝利だ！", "완벽한 팀 승리입니다!"),
    ("games_esports", "Que jogada absurda!", "What an insane play!", "太离谱的操作了！", "なんて神プレイだ！", "정말 미친 플레이네요!"),
    ("games_esports", "Cuidado com a emboscada!", "Watch out for the ambush!", "小心埋伏！", "待ち伏せに気をつけろ！", "매복을 조심해!"),
    ("games_esports", "Chefe final da fase!", "Final stage boss!", "最终关卡BOSS！", "ラスボス登場！", "최종 보스 등장!"),
    ("iptv_cinema", "Notícias de última hora!", "Breaking news!", "突发新闻！", "速報ニュース！", "속보입니다!"),
    ("iptv_cinema", "Transmissão ao vivo em alta definição", "High-definition live broadcast", "高清现场直播", "高画質生放送", "고화질 생방송"),
    ("iptv_cinema", "Voltamos já após os comerciais.", "We'll be right back after the break.", "广告之后马上回来。", "CMの後すぐ戻ります。", "광고 후에 바로 돌아오겠습니다."),
    ("iptv_cinema", "Gol! Que chute espetacular!", "Goal! What a spectacular shot!", "球进了！精彩绝伦的射门！", "ゴール！素晴らしいシュートだ！", "골! 정말 환상적인 슛이네요!"),
    ("iptv_cinema", "Fim de jogo, vitória confirmada!", "Full time, victory confirmed!", "比赛结束，锁定胜局！", "試合終了、勝利確定！", "경기 종료, 승리가 확정되었습니다!"),
    ("iptv_cinema", "Continua no próximo episódio...", "To be continued next episode...", "下集待续……", "次回へつづく……", "다음 화에 계속..."),
    ("iptv_cinema", "No episódio anterior...", "Previously on...", "前情提要……", "これまでのあらすじ……", "지난 이야기..."),
]

SUBJECTS = [
    ("Eu", "I", "我", "私", "나"),
    ("Você", "You", "你", "あなた", "너"),
    ("Ele", "He", "他", "彼", "그"),
    ("Ela", "She", "她", "彼女", "그녀"),
    ("Nós", "We", "我们", "私たち", "우리"),
    ("Eles", "They", "他们", "彼ら", "그들"),
    ("A equipe", "The team", "团队", "チーム", "팀"),
    ("O mestre", "The master", "师父", "師匠", "스승님"),
    ("Meu amigo", "My friend", "我的朋友", "私の友達", "내 친구"),
    ("Todo mundo", "Everyone", "大家", "みんな", "모두"),
    ("O herói", "The hero", "英雄", "ヒーロー", "영웅"),
    ("O criador", "The creator", "创作者", "クリエイター", "크리에이터"),
]

VERBS_OBJ = [
    ("quero assistir isso", "want to watch this", "想看这个", "これを見たい", "이걸 보고 싶어"),
    ("preciso saber a verdade", "need to know the truth", "需要知道真相", "真実を知る必要がある", "진실을 알아야 해"),
    ("vou resolver esse mistério", "will solve this mystery", "会解开这个谜团", "この謎を解く", "이 수수께끼를 풀 거야"),
    ("gosto muito desse canal", "really like this channel", "非常喜欢这个频道", "このチャンネルが大好き", "이 채널이 정말 좋아"),
    ("não posso acreditar nisso", "cannot believe this", "不敢相信这件事", "これが信じられない", "이걸 믿을 수 없어"),
    ("vou tentar mais uma vez", "will try one more time", "会再试一次", "もう一度やってみる", "한 번 더 해볼게"),
    ("encontrei a pista principal", "found the main clue", "找到了关键线索", "重要な手がかりを見つけた", "핵심 단서를 찾았어"),
    ("estou aprendendo novos idiomas", "am learning new languages", "正在学习新语言", "新しい言語を学んでいる", "새로운 언어를 배우고 있어"),
    ("vi essa cena no Bilibili", "saw this scene on Bilibili", "在B站看过这一幕", "このシーンをビリビリで見た", "이 장면을 빌리빌리에서 봤어"),
    ("adorei a qualidade da legenda", "loved the subtitle quality", "很喜欢这个字幕质量", "この字幕の質が気に入った", "이 자막 품질이 마음에 들어"),
    ("estou acompanhando a transmissão", "am following the broadcast", "正在看这场直播", "この配信を見ている", "이 생방송을 보고 있어"),
    ("vou compartilhar esse vídeo", "will share this video", "会分享这个视频", "この動画をシェアする", "이 영상을 공유할게"),
    ("esperava por esse momento", "waited for this moment", "一直等着这一刻", "この瞬間を待っていた", "이 순간을 기다렸어"),
    ("consegui vencer o desafio", "managed to beat the challenge", "成功完成了挑战", "この挑戦をクリアした", "도전을 성공적으로 마쳤어"),
    ("preciso de mais tempo", "need more time", "需要更多时间", "もっと時間が必要だ", "시간이 더 필요해"),
    ("estou pronto para começar", "am ready to start", "准备好开始了", "始める準備ができている", "시작할 준비가 됐어"),
    ("lembro perfeitamente disso", "remember this clearly", "清清楚楚记得这件事", "これをはっきり覚えている", "이걸 정확히 기억해"),
    ("vou proteger todo mundo", "will protect everyone", "会保护所有人", "みんなを守る", "모두를 지킬 거야"),
    ("ouvi um som estranho", "heard a strange sound", "听到了奇怪的声音", "変な音が聞こえた", "이상한 소리가 들렸어"),
    ("cheguei bem na hora", "arrived right on time", "刚好准时赶到", "ちょうど間に合った", "딱 제시간에 도착했어"),
    ("vou testar a tradução ao vivo", "will test live translation", "要测试实时翻译", "リアルタイム翻訳を試す", "실시간 번역을 테스트할게"),
    ("ativei as legendas na TV", "activated subtitles on TV", "在电视上开启了字幕", "テレビで字幕をオンにした", "TV에서 자막을 켰어"),
    ("descobri o segredo final", "discovered the final secret", "发现了最终秘密", "最後の秘密を見つけた", "마지막 비밀을 알아냈어"),
    ("terminei a missão com sucesso", "finished the mission successfully", "顺利完成了任务", "任務を無事に完了した", "임무를 성공적으로 마쳤어"),
    ("vou explicar como funciona", "will explain how it works", "来解释一下原理", "仕組みを説明する", "작동 방식을 설명할게"),
]

TIME_EXPRESSIONS = [
    ("agora mesmo", "right now", "就是现在", "今すぐ", "지금 당장"),
    ("hoje à noite", "tonight", "今天晚上", "今夜", "오늘 밤에"),
    ("amanhã cedo", "tomorrow morning", "明天早上", "明日の朝", "내일 아침에"),
    ("em cinco minutos", "in five minutes", "五分钟后", "5分後に", "5분 뒤에"),
    ("em uma hora", "in one hour", "一小时后", "1時間後に", "1시간 뒤에"),
    ("nesta semana", "this week", "这个星期", "今週", "이번 주에"),
    ("no próximo episódio", "in the next episode", "在下一集", "次の回で", "다음 화에서"),
    ("sempre que possível", "whenever possible", "只要有可能", "できる限りいつでも", "가능할 때마다"),
    ("antes do final", "before the end", "在结束之前", "終わる前に", "끝나기 전에"),
    ("depois do intervalo", "after the break", "在休息之后", "休憩の後に", "휴식 후에"),
    ("ontem à tarde", "yesterday afternoon", "昨天下午", "昨日の午後", "어제 오후에"),
    ("no fim de semana", "on the weekend", "在周末", "週末に", "주말에"),
    ("neste exato momento", "at this exact moment", "就在这一刻", "まさにこの瞬間", "바로 이 순간에"),
    ("muito em breve", "very soon", "很快", "もうすぐ", "아주 곧"),
    ("durante a live", "during the live stream", "在直播期间", "生配信中に", "라이브 방송 중에"),
    ("sem perder tempo", "without wasting time", "不浪费时间", "時間を無駄にせず", "시간을 낭비하지 않고"),
    ("na próxima temporada", "next season", "下一季", "次のシーズンに", "다음 시즌에"),
    ("desde o começo", "from the beginning", "从一开始", "最初から", "처음부터"),
    ("pela primeira vez", "for the first time", "第一次", "初めて", "처음으로"),
    ("mais tarde hoje", "later today", "今天晚些时候", "今日の後で", "오늘 나중에"),
]

MEDIA_TOPICS = [
    ("o filme", "the movie", "这部电影", "この映画", "이 영화"),
    ("o anime", "the anime", "这部动漫", "このアニメ", "이 애니메이션"),
    ("a série", "the series", "这部剧", "このドラマ", "이 드라마"),
    ("o jogo", "the game", "这款游戏", "このゲーム", "이 게임"),
    ("a trilha sonora", "the soundtrack", "原声音乐", "サウンドトラック", "사운드트랙"),
    ("o episódio", "the episode", "这一集", "このエピソード", "이 에피소드"),
    ("o personagem principal", "the main character", "主角", "主人公", "주인공"),
    ("o vilão", "the villain", "反派", "悪役", "악당"),
    ("a história", "the story", "这个故事", "この物語", "이 이야기"),
    ("o canal", "the channel", "这个频道", "このチャンネル", "이 채널"),
    ("a transmissão ao vivo", "the live stream", "这场直播", "この生配信", "이 생방송"),
    ("a batalha final", "the final battle", "最终之战", "最終決戦", "최종 전투"),
    ("o documentário", "the documentary", "这部纪录片", "このドキュメンタリー", "이 다큐멘터리"),
    ("a entrevista", "the interview", "这次采访", "このインタビュー", "이 인터뷰"),
    ("o lançamento", "the release", "这次发布", "このリリース", "이번 출시"),
    ("a animação", "the animation", "动画制作", "アニメーション", "애니메이션 작화"),
    ("o campeonato", "the tournament", "锦标赛", "大会", "토너먼트"),
    ("o servidor de IA", "the AI server", "人工智能服务器", "AIサーバー", "AI 서버"),
    ("o aplicativo da TV", "the TV app", "电视应用", "テレビアプリ", "TV 앱"),
    ("a legenda traduzida", "the translated subtitle", "翻译字幕", "翻訳字幕", "번역 자막"),
    ("o dorama coreano", "the Korean drama", "这部韩剧", "この韓国ドラマ", "이 한국 드라마"),
    ("o mangá colorido", "the colored manga", "彩色漫画", "カラー漫画", "컬러 만화"),
    ("o vídeo do YouTube", "the YouTube video", "这个YouTube视频", "このYouTube動画", "이 유튜브 영상"),
    ("o canal de notícias", "the news channel", "新闻频道", "ニュースチャンネル", "뉴스 채널"),
    ("o placar ao vivo", "the live score", "实时比分", "リアルタイムスコア", "실시간 스코어"),
]

MEDIA_STATES = [
    ("está incrível hoje", "is amazing today", "今天太棒了", "今日は最高だ", "오늘 정말 멋져요"),
    ("está muito engraçado", "is very funny", "非常搞笑", "とても面白い", "너무 웃겨요"),
    ("está super emocionante", "is super exciting", "超级激动人心", "すごくワクワクする", "엄청 흥미진진해요"),
    ("está rodando muito rápido", "is running very fast", "运行得非常快", "とても速く動いている", "아주 빠르게 작동해요"),
    ("é extremamente importante", "is extremely important", "极其重要", "非常に重要だ", "매우 중요해요"),
    ("está prestes a começar", "is about to start", "马上就要开始了", "もうすぐ始まる", "곧 시작하려고 해요"),
    ("está chegando ao clímax", "is reaching the climax", "正在达到高潮", "クライマックスに向かっている", "절정에 다다르고 있어요"),
    ("ficou com qualidade perfeita", "has perfect quality", "质量非常完美", "完璧なクオリティになった", "완벽한 품질이 되었어요"),
    ("surpreendeu todo mundo", "surprised everyone", "让所有人都惊讶", "みんなを驚かせた", "모두를 놀라게 했어요"),
    ("quebrou todos os recordes", "broke all records", "打破了所有记录", "すべての記録を塗り替えた", "모든 기록을 깼어요"),
    ("merece nota dez", "deserves a ten out of ten", "值得打满分", "満点に値する", "만점을 받을 만해요"),
    ("tem gráficos impressionantes", "has impressive graphics", "画面令人震撼", "圧倒的な映像美がある", "인상적인 그래픽을 갖췄어요"),
    ("está disponível em 4K", "is available in 4K", "支持4K画质", "4Kで視聴可能だ", "4K로 시청할 수 있어요"),
    ("foi traduzido em tempo real", "was translated in real time", "已实时翻译", "リアルタイムで翻訳された", "실시간으로 번역되었어요"),
    ("virou tendência mundial", "became a global trend", "成了全球热门", "世界的なトレンドになった", "전 세계적인 트렌드가 됐어요"),
    ("está protegido com criptografia", "is protected with encryption", "已启用加密保护", "暗号化で保護されている", "암호화로 보호되고 있어요"),
    ("foi recomendado pela comunidade", "was recommended by the community", "受到社区推荐", "コミュニティにおすすめされた", "커뮤니티에서 추천받았어요"),
    ("está sem anúncios", "is ad-free", "完全无广告", "広告なしだ", "광고가 없어요"),
    ("começou agora na TV", "just started on TV", "刚刚在电视上开始", "テレビで今始まった", "방금 TV에서 시작했어요"),
    ("é imperdível para fãs", "is a must-watch for fans", "粉丝必看", "ファン必見だ", "팬이라면 꼭 봐야 해요"),
]

QUESTION_PREFIXES = [
    ("Você sabia que", "Did you know that", "你知道吗，", "知っていますか、", "알고 있었나요? "),
    ("Você acha que", "Do you think that", "你觉得", "思いますか、", "생각하나요? "),
    ("É verdade que", "Is it true that", "真的吗，", "本当ですか、", "정말인가요? "),
    ("Alguém viu que", "Did anyone see that", "有人看到吗，", "誰か見ましたか、", "누가 봤나요? "),
    ("Quando será que", "When do you think", "你觉得什么时候", "いつ頃", "언제쯤 "),
]

VOCAB_WORDS = [
    ("vocabulario", "água", "water", "水", "水", "물"),
    ("vocabulario", "fogo", "fire", "火", "火", "불"),
    ("vocabulario", "vento", "wind", "风", "風", "바람"),
    ("vocabulario", "terra", "earth", "土", "土", "땅"),
    ("vocabulario", "trovão", "thunder", "雷", "雷", "번개"),
    ("vocabulario", "luz", "light", "光", "光", "빛"),
    ("vocabulario", "sombra", "shadow", "暗影", "影", "그림자"),
    ("vocabulario", "tempo", "time", "时间", "時間", "시간"),
    ("vocabulario", "espaço", "space", "空间", "空間", "공간"),
    ("vocabulario", "coração", "heart", "心脏", "心", "마음"),
    ("vocabulario", "esperança", "hope", "希望", "希望", "희망"),
    ("vocabulario", "coragem", "courage", "勇气", "勇気", "용기"),
    ("vocabulario", "amizade", "friendship", "友谊", "友情", "우정"),
    ("vocabulario", "família", "family", "家人", "家族", "가족"),
    ("vocabulario", "vitória", "victory", "胜利", "勝利", "승리"),
    ("vocabulario", "derrota", "defeat", "失败", "敗北", "패배"),
    ("vocabulario", "verdade", "truth", "真相", "真実", "진실"),
    ("vocabulario", "segredo", "secret", "秘密", "秘密", "비밀"),
    ("vocabulario", "destino", "destiny", "命运", "運命", "운명"),
    ("vocabulario", "liberdade", "freedom", "自由", "自由", "자유"),
    ("vocabulario", "justiça", "justice", "正义", "正義", "정의"),
    ("vocabulario", "energia", "energy", "能量", "エネルギー", "에너지"),
    ("vocabulario", "velocidade", "speed", "速度", "スピード", "속도"),
    ("vocabulario", "segurança", "security", "安全", "セキュリティ", "보안"),
    ("vocabulario", "futuro", "future", "未来", "未来", "미래"),
    ("vocabulario", "passado", "past", "过去", "過去", "과거"),
    ("vocabulario", "presente", "present", "现在", "現在", "현재"),
    ("vocabulario", "cidade", "city", "城市", "都市", "도시"),
    ("vocabulario", "mundo", "world", "世界", "世界", "세계"),
    ("vocabulario", "universo", "universe", "宇宙", "宇宙", "우주"),
]


def build_database(db_path: Path = DB_PATH, export_json: bool = True) -> int:
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()

    cur.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=NORMAL;
        PRAGMA temp_store=MEMORY;

        CREATE TABLE languages (
            code TEXT PRIMARY KEY,
            name_pt TEXT NOT NULL,
            native_name TEXT NOT NULL,
            bcp47 TEXT NOT NULL
        );

        CREATE TABLE dictionary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            pt_br TEXT NOT NULL,
            en TEXT NOT NULL,
            zh TEXT NOT NULL,
            ja TEXT NOT NULL,
            ko TEXT NOT NULL
        );

        CREATE VIRTUAL TABLE dictionary_fts USING fts5(
            category, pt_br, en, zh, ja, ko,
            content='dictionary',
            content_rowid='id'
        );

        CREATE TRIGGER dict_ai AFTER INSERT ON dictionary BEGIN
            INSERT INTO dictionary_fts(rowid, category, pt_br, en, zh, ja, ko)
            VALUES (new.id, new.category, new.pt_br, new.en, new.zh, new.ja, new.ko);
        END;

        CREATE TABLE translation_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            src_hash TEXT UNIQUE NOT NULL,
            src_lang TEXT NOT NULL,
            tgt_lang TEXT NOT NULL,
            src_text TEXT NOT NULL,
            tgt_text TEXT NOT NULL,
            engine TEXT NOT NULL,
            hits INTEGER DEFAULT 1,
            updated_at INTEGER NOT NULL
        );

        CREATE INDEX idx_tm_lookup ON translation_memory(src_hash, tgt_lang);
        CREATE INDEX idx_dict_cat ON dictionary(category);
    """)

    langs = [
        ("pt-BR", "Português (Brasil)", "Português", "pt-BR"),
        ("en", "Inglês", "English", "en-US"),
        ("zh", "Chinês (Mandarim)", "中文", "zh-CN"),
        ("ja", "Japonês", "日本語", "ja-JP"),
        ("ko", "Coreano", "한국어", "ko-KR"),
    ]
    cur.executemany("INSERT INTO languages VALUES (?, ?, ?, ?)", langs)

    rows = list(CURATED_ENTRIES) + list(VOCAB_WORDS)

    # 1. Dialogos expandidos (12 x 25 = 300)
    for s_pt, s_en, s_zh, s_ja, s_ko in SUBJECTS:
        for v_pt, v_en, v_zh, v_ja, v_ko in VERBS_OBJ:
            rows.append((
                "dialogo_expandido",
                f"{s_pt} {v_pt}.",
                f"{s_en} {v_en}.",
                f"{s_zh}{v_zh}。",
                f"{s_ja}は{v_ja}。",
                f"{s_ko}는 {v_ko}.",
            ))

    # 2. Acao + Tempo (12 x 25 x 20 = 6.000)
    for s_pt, s_en, s_zh, s_ja, s_ko in SUBJECTS:
        for v_pt, v_en, v_zh, v_ja, v_ko in VERBS_OBJ:
            for t_pt, t_en, t_zh, t_ja, t_ko in TIME_EXPRESSIONS:
                rows.append((
                    "acao_tempo",
                    f"{s_pt} {v_pt} {t_pt}.",
                    f"{s_en} {v_en} {t_en}.",
                    f"{s_zh}{t_zh}{v_zh}。",
                    f"{s_ja}は{t_ja}に{v_ja}。",
                    f"{s_ko}는 {t_ko} {v_ko}.",
                ))

    # 3. Midia & Reacao (25 x 20 = 500)
    for m_pt, m_en, m_zh, m_ja, m_ko in MEDIA_TOPICS:
        for st_pt, st_en, st_zh, st_ja, st_ko in MEDIA_STATES:
            rows.append((
                "midia_reacao",
                f"{m_pt.capitalize()} {st_pt}.",
                f"{m_en.capitalize()} {st_en}.",
                f"{m_zh}{st_zh}。",
                f"{m_ja}は{st_ja}。",
                f"{m_ko} {st_ko}.",
            ))

    # 4. Perguntas sobre Midia (5 x 25 x 20 = 2.500)
    for q_pt, q_en, q_zh, q_ja, q_ko in QUESTION_PREFIXES:
        for m_pt, m_en, m_zh, m_ja, m_ko in MEDIA_TOPICS:
            for st_pt, st_en, st_zh, st_ja, st_ko in MEDIA_STATES:
                rows.append((
                    "perguntas_midia",
                    f"{q_pt} {m_pt} {st_pt}?",
                    f"{q_en} {m_en} {st_en}?",
                    f"{q_zh}{m_zh}{st_zh}？",
                    f"{q_ja}{m_ja}は{st_ja}？",
                    f"{q_ko}{m_ko} {st_ko}?",
                ))

    # 5. Programacao de TV / Streaming (25 x 20 x 12 = 6.000)
    for m_pt, m_en, m_zh, m_ja, m_ko in MEDIA_TOPICS:
        for t_pt, t_en, t_zh, t_ja, t_ko in TIME_EXPRESSIONS:
            for s_pt, s_en, s_zh, s_ja, s_ko in SUBJECTS:
                rows.append((
                    "programacao_tv",
                    f"{s_pt} vamos acompanhar {m_pt} {t_pt}.",
                    f"{s_en} will watch {m_en} {t_en}.",
                    f"{s_zh}{t_zh}要看{m_zh}。",
                    f"{s_ja}は{t_ja}に{m_ja}を見る。",
                    f"{s_ko}는 {t_ko} {m_ko} 볼 거야.",
                ))

    cur.executemany(
        "INSERT INTO dictionary (category, pt_br, en, zh, ja, ko) VALUES (?, ?, ?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM dictionary").fetchone()[0]
    conn.close()

    if export_json:
        glossary = [
            {"category": r[0], "pt_br": r[1], "en": r[2], "zh": r[3], "ja": r[4], "ko": r[5]}
            for r in CURATED_ENTRIES + VOCAB_WORDS
        ]
        GLOSSARY_JSON_PATH.write_text(json.dumps(glossary, ensure_ascii=False, indent=2), encoding="utf-8")

    return total


if __name__ == "__main__":
    c = build_database()
    print(f"Super Banco Polyglot v8.0 gerado em {DB_PATH}: {c} registros paralelos ({c*5} frases em 5 idiomas).")
