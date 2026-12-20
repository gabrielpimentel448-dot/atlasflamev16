"""AtlasFlame Nexus Next-Gen Engines (v7.0 Hyperion-Nexus)."""
from __future__ import annotations
import importlib.util
from pathlib import Path
from atlasflame.engines.base import TranslationEngine, TranslationRequest

SUITE_ROOT = Path(__file__).resolve().parent.parent / "integrations" / "open_source_suite"

def _load_suite_module(rel_path: str, mod_name: str):
    target = SUITE_ROOT / rel_path
    spec = importlib.util.spec_from_file_location(mod_name, target)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

class TranslateGemmaEngine(TranslationEngine):
    name = "translategemma"
    def __init__(self, model: str = "translategemma:4b", base_url: str = "http://localhost:11434", chunk_words: int = 100) -> None:
        self.model, self.base_url, self.chunk_words, self._client = model, base_url, chunk_words, None
    def _get_client(self):
        if self._client is None:
            mod = _load_suite_module("23_translategemma_and_seedx/translategemma_seedx_translator.py", "af_tg_mod")
            self._client = mod.TranslateGemmaClient(model=self.model, base_url=self.base_url, chunk_words=self.chunk_words)
        return self._client
    def translate(self, req: TranslationRequest) -> str:
        return self._get_client().translate_text(req.text, src_lang=req.src_lang, tgt_lang=req.tgt_lang)

class SeedX7BEngine(TranslationEngine):
    name = "seedx_7b"
    def __init__(self, model_name: str = "ByteDance-Seed/Seed-X-PPO-7B", load_in_4bit: bool = True) -> None:
        self.model_name, self.load_in_4bit, self._engine = model_name, load_in_4bit, None
    def _get_engine(self):
        if self._engine is None:
            mod = _load_suite_module("23_translategemma_and_seedx/translategemma_seedx_translator.py", "af_seedx_mod")
            self._engine = mod.SeedX7BTranslator(model_name=self.model_name, load_in_4bit=self.load_in_4bit)
        return self._engine
    def translate(self, req: TranslationRequest) -> str:
        return self._get_engine().translate(req.text, tgt_lang=req.tgt_lang)

class MadladM2MEngine(TranslationEngine):
    name = "madlad_m2m"
    def __init__(self, family: str = "madlad", model_name: str | None = None) -> None:
        self.family, self.model_name, self._engine = family.lower(), model_name, None
    def _get_engine(self):
        if self._engine is None:
            mod = _load_suite_module("10_madlad400_and_m2m100/madlad_m2m_translator.py", "af_madlad_mod")
            self._engine = mod.M2M100Translator(self.model_name or "facebook/m2m100_418M") if self.family == "m2m100" else mod.MADLAD400Translator(self.model_name or "google/madlad400-3b-mt")
        return self._engine
    def translate(self, req: TranslationRequest) -> str:
        eng = self._get_engine()
        return eng.translate([req.text], src_lang=req.src_lang, tgt_lang=req.tgt_lang)[0] if self.family == "m2m100" else eng.translate([req.text], tgt_lang=req.tgt_lang)[0]

class AgenticMQMEngine(TranslationEngine):
    name = "agentic_mqm_3pass"
    def __init__(self, backend: str = "ollama", base_url: str = "http://localhost:11434", model: str = "gemma3:4b", domain: str = "geral") -> None:
        self.backend, self.base_url, self.model, self.domain, self._wf = backend, base_url, model, domain, None
    def _get_workflow(self):
        if self._wf is None:
            mod = _load_suite_module("21_agentic_multi_pass_translator/agentic_translation_pipeline.py", "af_mqm_mod")
            self._wf = mod.AgenticTranslationWorkflow(backend=self.backend, base_url=self.base_url, model=self.model)
        return self._wf
    def translate(self, req: TranslationRequest) -> str:
        return self._get_workflow().run(req.text, src_lang=req.src_lang, tgt_lang=req.tgt_lang, domain=self.domain, glossary=req.glossary)["final_translation"]
