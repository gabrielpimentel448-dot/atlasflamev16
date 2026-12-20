"""
AtlasFlame Automated Watch-Folder Daemon:
Monitora uma pasta `inbox/` e traduz automaticamente qualquer arquivo depositado para `outbox/`:
  - Legendas: .srt, .vtt (gera .srt, .vtt, .ass e .bilingual.srt com QC Broadcast)
  - Office & Livros: .docx, .xlsx, .csv, .epub, .pdf
  - Código & Texto: .txt, .md, .json, .py, .js, .ts, .cpp, .go
  - Manhua / Mangá: .png, .jpg, .jpeg, .webp
Evita reprocessar arquivos inalterados usando hash SHA-256 em manifesto JSON.
"""

from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from atlasflame.core.subtitle_io import SubtitleCue, SubtitleQualityController, parse_srt_or_vtt, save_subtitles
from atlasflame.engines.orchestrator import AtlasFlameOrchestrator
from atlasflame.media.doc_code_translator import AtlasFlameDocCodeTranslator
from atlasflame.media.manga_image_translator import AtlasFlameMangaTranslator
from atlasflame.media.office_pdf_epub_translator import AtlasFlameUniversalFileTranslator

OFFICE_EXTS = {".docx", ".xlsx", ".csv", ".epub", ".pdf"}
DOC_CODE_EXTS = {".txt", ".md", ".json", ".py", ".js", ".ts", ".cpp", ".c", ".go", ".sh"}
SUB_EXTS = {".srt", ".vtt"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


class AtlasFlameWatchFolder:
    def __init__(
        self,
        orchestrator: AtlasFlameOrchestrator,
        inbox_dir: Path,
        outbox_dir: Path,
        src_lang: str = "auto",
        bilingual: bool = False,
    ) -> None:
        self.orchestrator = orchestrator
        self.inbox_dir = inbox_dir
        self.outbox_dir = outbox_dir
        self.src_lang = src_lang
        self.bilingual = bilingual
        self.inbox_dir.mkdir(parents=True, exist_ok=True)
        self.outbox_dir.mkdir(parents=True, exist_ok=True)
        self.manifest_path = self.outbox_dir / "watch_manifest.json"
        self.manifest: dict[str, dict] = {}
        if self.manifest_path.exists():
            self.manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))

        self.doc_tr = AtlasFlameDocCodeTranslator(orchestrator)
        self.office_tr = AtlasFlameUniversalFileTranslator(orchestrator)
        self.manga_tr = AtlasFlameMangaTranslator(orchestrator)

    @staticmethod
    def _file_hash(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def _save_manifest(self) -> None:
        self.manifest_path.write_text(json.dumps(self.manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    def process_file(self, file_path: Path) -> dict | None:
        if not file_path.is_file() or file_path.name.startswith("."):
            return None

        fhash = self._file_hash(file_path)
        prev = self.manifest.get(file_path.name)
        if prev and prev.get("sha256") == fhash:
            return None  # Já processado sem alterações

        ext = file_path.suffix.lower()
        result_info: dict = {"file": file_path.name, "sha256": fhash, "processed_at": datetime.now(timezone.utc).isoformat()}

        if ext in SUB_EXTS:
            cues = parse_srt_or_vtt(file_path.read_text(encoding="utf-8"))
            resps = self.orchestrator.translate_batch_concurrent([(c.text, self.src_lang) for c in cues])
            raw = [SubtitleCue(i, c.start_ms, c.end_ms, r.translated_text, c.text, r.src_lang) for i, (c, r) in enumerate(zip(cues, resps), 1)]
            clean, rep = SubtitleQualityController().process(raw)
            srt_out = self.outbox_dir / f"{file_path.stem}.pt-BR.srt"
            vtt_out = self.outbox_dir / f"{file_path.stem}.pt-BR.vtt"
            ass_out = self.outbox_dir / f"{file_path.stem}.pt-BR.ass"
            save_subtitles(clean, srt_out, vtt_out, ass_out)
            result_info.update({"type": "subtitle", "cues": rep.total_cues, "output": str(srt_out)})
        elif ext in OFFICE_EXTS:
            out_suffix = ".md" if ext == ".pdf" else ext
            out_p = self.outbox_dir / f"{file_path.stem}.pt-BR{out_suffix}"
            res = self.office_tr.translate_any(file_path, out_p, src_lang=self.src_lang, bilingual=self.bilingual)
            result_info.update({"type": "office", **res})
        elif ext in DOC_CODE_EXTS:
            out_p = self.outbox_dir / f"{file_path.stem}.pt-BR{ext}"
            saved = self.doc_tr.translate_file(file_path, out_p, src_lang=self.src_lang)
            result_info.update({"type": "doc_code", "output": str(saved)})
        elif ext in IMAGE_EXTS:
            out_p = self.outbox_dir / f"{file_path.stem}.pt-BR.png"
            res = self.manga_tr.translate_image(file_path, out_p, src_lang=self.src_lang)
            result_info.update({"type": "manga", **res})
        else:
            return None

        self.manifest[file_path.name] = result_info
        self._save_manifest()
        return result_info

    def scan_once(self) -> list[dict]:
        processed: list[dict] = []
        for fp in sorted(self.inbox_dir.iterdir()):
            try:
                info = self.process_file(fp)
                if info:
                    processed.append(info)
            except Exception as exc:
                processed.append({"file": fp.name, "error": str(exc)})
        return processed

    def run_forever(self, poll_interval_sec: float = 2.0) -> None:
        print(f"[AtlasFlame Watch-Folder] Monitorando '{self.inbox_dir.resolve()}' -> '{self.outbox_dir.resolve()}'")
        try:
            while True:
                items = self.scan_once()
                for it in items:
                    print(f"  [WATCH OK] {it.get('file')} -> {it.get('output', it.get('error'))}")
                time.sleep(poll_interval_sec)
        except KeyboardInterrupt:
            print("\n[AtlasFlame Watch-Folder] Encerrado.")
