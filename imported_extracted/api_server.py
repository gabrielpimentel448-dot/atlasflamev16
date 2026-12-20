"""
API REST Unificada (FastAPI) v3.0 compatível com LibreTranslate + Extensão MV3 + Catálogo + Avaliação.
Execute com:
  uvicorn api_server:app --app-dir 09_unified_fastapi_server --host 0.0.0.0 --port 8080 --reload
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
for sub in (
    "01_nllb_200_meta",
    "02_argos_offline",
    "03_opus_mt_marian",
    "06_local_llm_translator",
    "10_madlad400_and_m2m100",
    "14_evaluation_bleu_chrf_comet",
    "18_hunyuan_mt_and_glossary",
    "21_agentic_multi_pass_translator",
    "23_translategemma_and_seedx",
):
    sys.path.append(str(ROOT / sub))

app = FastAPI(title="Open-Source AI Translation & Training Unified API", version="4.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_MODEL_CACHE: Dict[str, object] = {}


class TranslateRequest(BaseModel):
    q: str
    source: str = "en"
    target: str = "pt"
    engine: str = "argos"
    model: Optional[str] = None
    glossary: Optional[Dict[str, str]] = None


class EvaluateRequest(BaseModel):
    hypotheses: List[str]
    references: List[str]


@app.get("/health")
def health():
    return {"status": "ok", "version": "4.0.0", "loaded_engines": list(_MODEL_CACHE.keys())}


@app.get("/catalog")
def get_catalog(category: Optional[str] = None, trainable_only: bool = False):
    catalog_file = ROOT / "catalog" / "ai_translation_training_catalog.json"
    data = json.loads(catalog_file.read_text(encoding="utf-8"))
    projects = data["projects"]
    if category:
        projects = [p for p in projects if p["category"] == category]
    if trainable_only:
        projects = [p for p in projects if p.get("supports_training")]
    return {"total": len(projects), "projects": projects}


@app.get("/languages")
def languages():
    return [
        {"code": "pt", "name": "Portuguese"},
        {"code": "en", "name": "English"},
        {"code": "es", "name": "Spanish"},
        {"code": "fr", "name": "French"},
        {"code": "de", "name": "German"},
        {"code": "ja", "name": "Japanese"},
        {"code": "zh", "name": "Chinese"},
    ]


@app.post("/translate")
def translate(req: TranslateRequest):
    engine = req.engine.lower()
    try:
        if engine == "argos":
            from argos_offline_translator import translate_offline
            translated = translate_offline(req.q, req.source, req.target)

        elif engine == "nllb":
            from nllb_translator import NLLB200Translator
            key = f"nllb:{req.model or 'default'}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = NLLB200Translator(
                    model_name=req.model or "facebook/nllb-200-distilled-600M"
                )
            translated = _MODEL_CACHE[key].translate_text(req.q, req.source, req.target)

        elif engine == "opus":
            from opus_mt_translator import OpusMTTranslator
            key = f"opus:{req.source}-{req.target}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = OpusMTTranslator(req.source, req.target, req.model)
            translated = _MODEL_CACHE[key].translate([req.q])[0]

        elif engine == "ollama":
            from ollama_ltengine_client import LocalLLMTranslator
            client = LocalLLMTranslator(backend="ollama", model=req.model or "gemma3:4b")
            translated = client.translate(req.q, req.source, req.target, glossary=req.glossary)

        elif engine == "madlad400":
            from madlad_m2m_translator import MADLAD400Translator
            key = f"madlad:{req.model or 'google/madlad400-3b-mt'}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = MADLAD400Translator(req.model or "google/madlad400-3b-mt")
            translated = _MODEL_CACHE[key].translate([req.q], tgt_lang=req.target)[0]

        elif engine == "m2m100":
            from madlad_m2m_translator import M2M100Translator
            key = f"m2m100:{req.model or 'facebook/m2m100_418M'}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = M2M100Translator(req.model or "facebook/m2m100_418M")
            translated = _MODEL_CACHE[key].translate([req.q], src_lang=req.source, tgt_lang=req.target)[0]

        elif engine == "hunyuan_mt":
            from hunyuan_mt_translator import HunyuanMTTranslator
            key = f"hymt:{req.model or 'tencent/HY-MT1.5-1.8B'}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = HunyuanMTTranslator(req.model or "tencent/HY-MT1.5-1.8B")
            translated = _MODEL_CACHE[key].translate(req.q, target_language=req.target, glossary=req.glossary)

        elif engine == "agentic":
            from agentic_translation_pipeline import AgenticTranslationWorkflow
            wf = AgenticTranslationWorkflow(model=req.model or "gemma3:4b")
            result = wf.run(req.q, src_lang=req.source, tgt_lang=req.target, glossary=req.glossary)
            translated = result["final_translation"]

        elif engine == "translategemma":
            from translategemma_seedx_translator import TranslateGemmaClient
            client = TranslateGemmaClient(model=req.model or "translategemma:4b")
            translated = client.translate_text(req.q, src_lang=req.source, tgt_lang=req.target)

        elif engine == "seedx":
            from translategemma_seedx_translator import SeedX7BTranslator
            key = f"seedx:{req.model or 'ByteDance-Seed/Seed-X-PPO-7B'}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = SeedX7BTranslator(req.model or "ByteDance-Seed/Seed-X-PPO-7B")
            translated = _MODEL_CACHE[key].translate(req.q, tgt_lang=req.target)

        else:
            raise HTTPException(status_code=400, detail=f"Motor não suportado: {engine}")

        return {"translatedText": translated, "engine": engine}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/evaluate")
def evaluate(req: EvaluateRequest):
    from evaluate_translations import compute_lexical_metrics
    return compute_lexical_metrics(req.hypotheses, req.references)


@app.post("/translate_file")
async def translate_file(
    file: UploadFile = File(...),
    source: str = Form("en"),
    target: str = Form("pt"),
    engine: str = Form("argos"),
):
    content = (await file.read()).decode("utf-8", errors="replace")
    res = translate(TranslateRequest(q=content, source=source, target=target, engine=engine))
    return {"filename": file.filename, "translatedText": res["translatedText"], "engine": engine}
