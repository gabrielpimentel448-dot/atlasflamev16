"""AtlasFlame Nexus Structural Document & Bilingual PDF Bridge (v7.0 Hyperion-Nexus)."""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path
from atlasflame.engines.orchestrator import AtlasFlameOrchestrator

SUITE_ROOT = Path(__file__).resolve().parent.parent / "integrations" / "open_source_suite"

def _load_mod(rel_path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, SUITE_ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

class NexusDocumentBridge:
    def __init__(self, orchestrator: AtlasFlameOrchestrator) -> None:
        self.orchestrator = orchestrator
        self._doc_mod = _load_mod("20_document_markdown_html_epub_translator/doc_structure_translator.py", "af_doc20")
        self._pdf_mod = _load_mod("25_adaptive_tm_and_pdf_ocr/adaptive_tm_pdf_ocr.py", "af_pdf25")

    def translate_file(self, input_path: Path, output_path: Path | None = None, src_lang: str = "auto", tgt_lang: str = "pt") -> dict:
        ext = input_path.suffix.lower()
        out_p = output_path or input_path.with_name(f"{input_path.stem}.pt-BR{'.md' if ext == '.pdf' else ext}")
        out_p.parent.mkdir(parents=True, exist_ok=True)
        tr_fn = lambda s: self.orchestrator.translate(s, src_lang=src_lang, tgt_lang=tgt_lang).translated_text
        details: dict = {"format": ext}
        if ext == ".md":
            out_p.write_text(self._doc_mod.translate_markdown(input_path.read_text(encoding="utf-8"), tr_fn), encoding="utf-8")
        elif ext == ".json":
            obj = json.loads(input_path.read_text(encoding="utf-8"))
            out_p.write_text(json.dumps(self._doc_mod.translate_json_i18n(obj, tr_fn), ensure_ascii=False, indent=2), encoding="utf-8")
        elif ext in (".html", ".xhtml", ".htm"):
            out_p.write_text(self._doc_mod.translate_html(input_path.read_text(encoding="utf-8"), tr_fn), encoding="utf-8")
        elif ext == ".epub":
            details["chapters_translated"] = self._doc_mod.translate_epub(input_path, out_p, tr_fn)
        elif ext == ".pdf":
            details["pages_processed"] = self._pdf_mod.translate_pdf_to_bilingual_markdown(str(input_path), str(out_p), tr_fn)
        else:
            raise ValueError(f"Extensão não suportada: {ext}")
        return {"input": str(input_path.resolve()), "output": str(out_p.resolve()), **details}
