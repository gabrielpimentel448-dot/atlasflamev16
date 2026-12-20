# Atlas Flame v16 — áudio e legendas

Este pacote adiciona uma base modular para reconhecimento de fala, tradução,
formatação de legendas e integração com Android TV:

- `design/`: painel web, configuração visual e logotipo SVG em camadas.
- `src/audio_live/`: VAD PCM16, ASR local/remoto e hub de processamento.
- `src/subtitles_auto/`: quebra, temporização e exportação SRT/VTT/ASS.
- `src/tv_global/`: booster HTTP local e comandos de acessibilidade via ADB.
- `config/`: perfis de design e configurações por ambiente.
- `deploy/`: instruções para Termux e Android TV.
- `tests/`: testes sem dependências externas.

## Limites atuais

O reconhecimento requer pelo menos um backend configurado: `faster-whisper`,
`whisper.cpp`, Groq ou OpenAI. Para provedores remotos, o áudio é enviado ao
endpoint definido por variável de ambiente. A tradução passa pela API Atlas
em `http://127.0.0.1:8787/v1/ia/traduzir`; a chave do provedor permanece no
servidor.

O booster pode formatar/encaminhar texto e configurar legendas de acessibilidade
via ADB, mas o Android não fornece acesso geral ao áudio interno de outros
aplicativos. A captura contínua do áudio da TV, a sobreposição de legendas por
cima de outros apps e a detecção automática do app de streaming exigem suporte
específico do dispositivo/firmware e não são implementadas por este pacote.

## Testes locais

```sh
python3 -m unittest discover -s tests -v
python3 src/subtitles_auto/subtitle_automation_engine.py --self-test
```

Consulte `deploy/README.md` para configuração e inicialização protegida na LAN.
