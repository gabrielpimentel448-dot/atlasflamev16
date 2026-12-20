import { pipeline } from "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.1.2";

const engineEl = document.getElementById("engine");
const srcEl = document.getElementById("srcLang");
const tgtEl = document.getElementById("tgtLang");
const inputEl = document.getElementById("inputText");
const outputEl = document.getElementById("outputText");
const statusEl = document.getElementById("status");
const btn = document.getElementById("translateBtn");

const pipelineCache = {};

async function loadPipeline(modelId) {
  if (!pipelineCache[modelId]) {
    statusEl.textContent = `Carregando modelo ${modelId} (ONNX q8) no navegador...`;
    pipelineCache[modelId] = await pipeline("translation", modelId, {
      dtype: "q8",
      progress_callback: (data) => {
        if (data.status === "progress") {
          statusEl.textContent = `Baixando ${data.file}: ${Math.round(data.progress)}%`;
        }
      },
    });
  }
  return pipelineCache[modelId];
}

async function callLocalApi(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(`Erro HTTP ${res.status} em ${url}`);
  const data = await res.json();
  return data.translatedText;
}

btn.addEventListener("click", async () => {
  const text = inputEl.value.trim();
  if (!text) return;

  const [srcNllb, srcIso] = srcEl.value.split("|");
  const [tgtNllb, tgtIso] = tgtEl.value.split("|");

  btn.disabled = true;
  outputEl.value = "";
  const t0 = performance.now();

  try {
    if (engineEl.value === "browser_nllb") {
      const translator = await loadPipeline("Xenova/nllb-200-distilled-600M");
      statusEl.textContent = "Traduzindo localmente com NLLB-200...";
      const output = await translator(text, { src_lang: srcNllb, tgt_lang: tgtNllb });
      outputEl.value = output[0].translation_text;
    } else if (engineEl.value === "browser_opus_en_pt") {
      const translator = await loadPipeline("Xenova/opus-mt-en-ROMANCE");
      statusEl.textContent = "Traduzindo localmente com OPUS-MT...";
      const output = await translator(`>>pt<< ${text}`);
      outputEl.value = output[0].translation_text;
    } else if (engineEl.value === "fastapi_local") {
      statusEl.textContent = "Consultando API Unificada local (FastAPI)...";
      outputEl.value = await callLocalApi("http://localhost:8080/translate", {
        q: text, source: srcIso, target: tgtIso, engine: "argos",
      });
    } else {
      statusEl.textContent = "Consultando servidor local LibreTranslate / LTEngine...";
      outputEl.value = await callLocalApi("http://localhost:5000/translate", {
        q: text, source: srcIso, target: tgtIso, format: "text",
      });
    }
    statusEl.textContent = `Concluído em ${((performance.now() - t0) / 1000).toFixed(2)}s.`;
  } catch (err) {
    statusEl.textContent = `Erro: ${err.message}`;
  } finally {
    btn.disabled = false;
  }
});
