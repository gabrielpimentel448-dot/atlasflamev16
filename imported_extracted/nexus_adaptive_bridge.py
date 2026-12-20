"""AtlasFlame Nexus Adaptive Memory Bridge (v7.0 Hyperion-Nexus)."""
from __future__ import annotations
import importlib.util
from pathlib import Path

SUITE_MOD_25 = Path(__file__).resolve().parent.parent / "integrations" / "open_source_suite" / "25_adaptive_tm_and_pdf_ocr" / "adaptive_tm_pdf_ocr.py"

class NexusAdaptiveMemoryBridge:
    def __init__(self, db_path: str | Path = "output/atlasflame_v7_adaptive_tm.sqlite3") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        spec = importlib.util.spec_from_file_location("af_adaptive_tm_mod", SUITE_MOD_25)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self._tm = mod.AdaptiveTranslationMemory(str(self.db_path))

    def learn(self, source_text: str, target_text: str, src_lang: str = "en", tgt_lang: str = "pt", domain: str = "geral") -> None:
        self._tm.learn(source_text, target_text, src_lang=src_lang, tgt_lang=tgt_lang, domain=domain)

    def lookup(self, source_text: str, src_lang: str = "en", tgt_lang: str = "pt", domain: str = "geral", min_fuzzy_score: float = 0.82) -> dict:
        exact = self._tm.exact_lookup(source_text, src_lang=src_lang, tgt_lang=tgt_lang, domain=domain)
        if exact:
            return {"hit_type": "exact", "translation": exact, "score": 1.0, "fuzzy_candidates": []}
        fuzzy = self._tm.fuzzy_lookup(source_text, src_lang=src_lang, tgt_lang=tgt_lang, domain=domain, min_score=min_fuzzy_score, top_k=3)
        return {"hit_type": "fuzzy" if fuzzy else "miss", "translation": fuzzy[0]["target"] if fuzzy else None, "score": fuzzy[0]["score"] if fuzzy else 0.0, "fuzzy_candidates": fuzzy}

    def export_jsonl(self, output_path: str | Path, src_lang: str = "en", tgt_lang: str = "pt") -> int:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        return self._tm.export_training_jsonl(str(out), src_lang=src_lang, tgt_lang=tgt_lang)

    def close(self) -> None:
        self._tm.close()
