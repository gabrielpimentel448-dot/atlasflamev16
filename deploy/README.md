# Áudio e legendas no Termux

## Requisitos

- Python 3.10+; não há dependência obrigatória de pacotes Python.
- `adb` e depuração ADB habilitada na Android TV para alterar as preferências
  nativas de legenda.
- Um backend ASR opcional: `faster-whisper`, `whisper.cpp`, Groq ou OpenAI.
- A API Atlas em `8787`, com token compartilhado quando acessada pela LAN.

## Inicialização protegida

Na mesma sessão do Termux, configure um token forte e a origem exata da UI:

```sh
export ATLAS_ACCESS_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export ATLAS_ALLOWED_ORIGIN="http://<IP-TERMUX>:8080"
export ATLAS_TV_ADB="192.168.15.42:5555"
```

Inicie a API de tradução conforme `DEPLOY_TERMUX_ANDROID_TV.md`; em outra
sessão, exporte os mesmos valores e inicie o booster:

```sh
export ATLAS_ACCESS_TOKEN="<mesmo-token>"
export ATLAS_ALLOWED_ORIGIN="http://<IP-TERMUX>:8080"
export ATLAS_TV_ADB="192.168.15.42:5555"
python src/tv_global/atlasflame_tv_global_booster.py --serve --host 0.0.0.0 --port 8768
```

O booster escuta em `127.0.0.1:8768` por padrão. O bind em `0.0.0.0` é
recusado sem token de pelo menos 24 caracteres e `ATLAS_ALLOWED_ORIGIN`.
Não encaminhe as portas da API/booster na internet. O tráfego HTTP da LAN não
criptografa o token; use somente uma rede confiável.

## ASR e pipeline

- `faster-whisper`: instale o pacote no ambiente local e configure
  `ATLAS_ASR_DEVICE` / `ATLAS_ASR_COMPUTE_TYPE`.
- `whisper.cpp`: configure `ATLAS_WHISPER_CPP_BIN` e
  `ATLAS_WHISPER_CPP_MODEL`.
- Groq: `GROQ_API_KEY`, opcionalmente `ATLAS_GROQ_TRANSCRIPT_URL` e
  `ATLAS_GROQ_ASR_MODEL`.
- OpenAI: `OPENAI_API_KEY`, opcionalmente `ATLAS_OPENAI_TRANSCRIPT_URL` e
  `ATLAS_OPENAI_ASR_MODEL`.

Chaves de provedor são lidas apenas do ambiente e nunca devem ser colocadas no
APK, HTML, JSON de configuração ou repositório. Backends remotos recebem o
áudio para transcrição; confirme a política de privacidade do provedor.
`AtlasFlameUnifiedHub` envia texto para a API Atlas em `8787`, que faz a
tradução no servidor, e opcionalmente entrega a legenda ao booster em `8768`.

Este pacote não captura o áudio interno dos aplicativos da TV. Para processar
áudio, o chamador deve fornecer PCM mono, signed 16-bit little-endian a 16 kHz.
As preferências ADB de legenda não garantem que um aplicativo de streaming
exiba uma sobreposição externa.
