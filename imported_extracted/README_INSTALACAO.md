# IA Própria v6.0 — Arquitetura Open-Source NVIDIA + Gemini + Navegação Autônoma

Este pacote reúne o código-fonte completo em Python pronto para rodar em **PC** ou **Servidor Linux/VPS** (inclusive com painel HTTP para você acionar pelo navegador do celular).

## Arquivos incluídos
1. `nucleo_ia_nvidia_gemini.py`: motor completo unindo:
   - **NVIDIA NIM** (cliente OpenAI-compatível para `https://integrate.api.nvidia.com/v1` ou container local `http://0.0.0.0:8000/v1`, modelos como `meta/llama-3.3-70b-instruct` e `nvidia/llama-3.1-nemotron-70b-instruct`).
   - **Guardrails (padrão NVIDIA NeMo Guardrails)**: bloqueia tentativas de prompt injection na página, protege campos sensíveis (senhas/CPF/cartão) e valida limites de marcação (`marque até N`).
   - **Orquestrador Mixture of Agents + ReWOO (padrão NVIDIA NeMo Agent Toolkit)**: roteia entre NVIDIA NIM, Conector Gemini e motor determinístico local com o seu perfil.
   - **Conector Gemini (`google-genai`)**: texto estruturado, visão/OCR de capturas de tela e conversão de coordenadas `0–1000` (Computer Use).
   - **Navegação Autônoma (`Playwright`)**: sessão persistente (mantém login), mapeamento DOM/ARIA, ranqueamento Swagbucks por `SB/min` e auditoria em JSONL.
2. `config_nemo_workflow.yml`: receita YAML pronta no padrão oficial do **NVIDIA NeMo Agent Toolkit**.
3. `requirements.txt`: lista de dependências Python.

## Instalação (PC ou VPS Linux / GitHub Codespaces)
```bash
pip install -r requirements.txt
playwright install chromium
```

## Configuração das chaves (opcional — sem chaves roda no modo determinístico local)
```bash
# Chave gratuita/desenvolvedor da NVIDIA (build.nvidia.com)
export NVIDIA_API_KEY="nvapi-..."

# Chave da API do Google Gemini (aistudio.google.com)
export GEMINI_API_KEY="AIza..."
```
*(No Windows PowerShell, use `$env:NVIDIA_API_KEY="..."` e `$env:GEMINI_API_KEY="..."`.)*

## Como executar
1. **Autoteste completo (sem abrir navegador):**
   ```bash
   python nucleo_ia_nvidia_gemini.py --autoteste
   ```
2. **Navegação ao vivo com pausa para login na primeira vez:**
   ```bash
   python nucleo_ia_nvidia_gemini.py --url "https://www.swagbucks.com/surveys" --permitido --pausar-login
   ```
3. **Subir servidor/API para acionar pelo celular (quando hospedado em PC ou VPS):**
   ```bash
   python nucleo_ia_nvidia_gemini.py --servidor --porta 8080
   ```

## Repositórios oficiais open-source da NVIDIA para expandir ainda mais
- **NVIDIA NeMo Agent Toolkit:** `https://github.com/NVIDIA/NeMo-Agent-Toolkit`
- **NVIDIA NeMo Guardrails:** `https://github.com/NVIDIA/NeMo-Guardrails`
- **NVIDIA NeMo Framework (treino/fine-tuning):** `https://github.com/NVIDIA/NeMo`
- **NVIDIA TensorRT-LLM (inferência rápida):** `https://github.com/NVIDIA/TensorRT-LLM`
- **Catálogo de modelos NVIDIA NIM:** `https://build.nvidia.com/`
