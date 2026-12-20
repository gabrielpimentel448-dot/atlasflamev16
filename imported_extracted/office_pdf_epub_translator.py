"""
AtlasFlame Universal File Translator (.PDF, .DOCX, .XLSX, .CSV, .EPUB):
Traduz documentos completos para Português do Brasil preservando estrutura,
tabelas, fórmulas do Excel (=SUM...), tags XHTML de EPUB e paginação de PDF.
"""

from __future__ import annotations

import csv
import re
import zipfile
from pathlib import Path

from atlasflame.engines.orchestrator import AtlasFlameOrchestrator

HTML_TEXT_NODE_RE = re.compile(r"(>)([^<]+)(<)")
NUMERIC_RE = re.compile(r"^\s*[-+]?(\d+([.,]\d+)?)\s*%?\s*$")


class AtlasFlameUniversalFileTranslator:
    def __init__(self, orchestrator: AtlasFlameOrchestrator) -> None:
        self.orchestrator = orchestrator

    def _translate_text(self, text: str, src_lang: str) -> str:
        s = text.strip()
        if not s or NUMERIC_RE.match(s):
            return text
        return self.orchestrator.translate(s, src_lang=src_lang).translated_text

    def translate_docx(self, input_path: Path, output_path: Path | None = None, src_lang: str = "auto") -> dict:
        try:
            import docx
        except ImportError as exc:
            raise RuntimeError("Instale 'python-docx': pip install python-docx") from exc

        doc = docx.Document(str(input_path))
        paragraphs_translated = 0
        cells_translated = 0

        for p in doc.paragraphs:
            if p.text.strip():
                p.text = self._translate_text(p.text, src_lang)
                paragraphs_translated += 1

        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        cell.text = self._translate_text(cell.text, src_lang)
                        cells_translated += 1

        dest = output_path or input_path.with_name(f"{input_path.stem}.pt-BR.docx")
        dest.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(dest))
        return {"format": "docx", "output": str(dest), "paragraphs": paragraphs_translated, "table_cells": cells_translated}

    def translate_xlsx(self, input_path: Path, output_path: Path | None = None, src_lang: str = "auto") -> dict:
        try:
            import openpyxl
        except ImportError as exc:
            raise RuntimeError("Instale 'openpyxl': pip install openpyxl") from exc

        wb = openpyxl.load_workbook(str(input_path))
        cells_translated = 0
        formulas_preserved = 0

        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for cell in row:
                    val = cell.value
                    if isinstance(val, str):
                        if val.strip().startswith("="):
                            formulas_preserved += 1
                            continue
                        if val.strip() and not NUMERIC_RE.match(val):
                            cell.value = self._translate_text(val, src_lang)
                            cells_translated += 1

        dest = output_path or input_path.with_name(f"{input_path.stem}.pt-BR.xlsx")
        dest.parent.mkdir(parents=True, exist_ok=True)
        wb.save(str(dest))
        return {
            "format": "xlsx",
            "output": str(dest),
            "sheets": len(wb.worksheets),
            "cells_translated": cells_translated,
            "formulas_preserved": formulas_preserved,
        }

    def translate_csv(self, input_path: Path, output_path: Path | None = None, src_lang: str = "auto") -> dict:
        dest = output_path or input_path.with_name(f"{input_path.stem}.pt-BR.csv")
        dest.parent.mkdir(parents=True, exist_ok=True)
        rows_count = 0
        cells_translated = 0

        with input_path.open("r", encoding="utf-8", newline="") as fin:
            reader = list(csv.reader(fin))

        out_rows = []
        for row in reader:
            rows_count += 1
            new_row = []
            for cell in row:
                if cell.strip() and not NUMERIC_RE.match(cell):
                    new_row.append(self._translate_text(cell, src_lang))
                    cells_translated += 1
                else:
                    new_row.append(cell)
            out_rows.append(new_row)

        with dest.open("w", encoding="utf-8", newline="") as fout:
            writer = csv.writer(fout)
            writer.writerows(out_rows)
        return {"format": "csv", "output": str(dest), "rows": rows_count, "cells_translated": cells_translated}

    def translate_epub(self, input_path: Path, output_path: Path | None = None, src_lang: str = "auto", bilingual: bool = False) -> dict:
        """Desempacota EPUB, traduz nós de texto XHTML preservando toda a estrutura HTML/CSS e reempacota."""
        dest = output_path or input_path.with_name(f"{input_path.stem}.pt-BR.epub")
        dest.parent.mkdir(parents=True, exist_ok=True)
        chapters_translated = 0
        nodes_translated = 0

        def _translate_xhtml(xhtml: str) -> str:
            nonlocal nodes_translated

            def _repl(match: re.Match[str]) -> str:
                nonlocal nodes_translated
                raw = match.group(2)
                if not raw.strip() or NUMERIC_RE.match(raw):
                    return match.group(0)
                lead = raw[: len(raw) - len(raw.lstrip())]
                trail = raw[len(raw.rstrip()) :]
                tr = self._translate_text(raw.strip(), src_lang)
                nodes_translated += 1
                if bilingual and tr != raw.strip():
                    return f"{match.group(1)}{lead}{tr}<br/><small><i>{raw.strip()}</i></small>{trail}{match.group(3)}"
                return f"{match.group(1)}{lead}{tr}{trail}{match.group(3)}"

            return HTML_TEXT_NODE_RE.sub(_repl, xhtml)

        with zipfile.ZipFile(input_path, "r") as zin, zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for info in zin.infolist():
                raw_bytes = zin.read(info.filename)
                if info.filename.lower().endswith((".xhtml", ".html", ".htm")):
                    translated_str = _translate_xhtml(raw_bytes.decode("utf-8", errors="ignore"))
                    zout.writestr(info, translated_str.encode("utf-8"))
                    chapters_translated += 1
                else:
                    # Preserva mimetype sem compressão conforme especificação EPUB
                    if info.filename == "mimetype":
                        zout.writestr(info, raw_bytes, compress_type=zipfile.ZIP_STORED)
                    else:
                        zout.writestr(info, raw_bytes)

        return {
            "format": "epub",
            "output": str(dest),
            "chapters_translated": chapters_translated,
            "nodes_translated": nodes_translated,
            "bilingual": bilingual,
        }

    def translate_pdf(self, input_path: Path, output_path: Path | None = None, src_lang: str = "auto", bilingual: bool = True) -> dict:
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("Instale 'pypdf': pip install pypdf") from exc

        reader = PdfReader(str(input_path))
        md_lines: list[str] = [f"# Tradução AtlasFlame PT-BR — {input_path.name}\n"]
        blocks_translated = 0

        for page_num, page in enumerate(reader.pages, start=1):
            raw_text = (page.extract_text() or "").strip()
            md_lines.append(f"\n## Página {page_num}\n")
            if not raw_text:
                md_lines.append("*(Página sem texto extraível / imagem)*\n")
                continue
            for line in [l.strip() for l in raw_text.splitlines() if l.strip()]:
                tr = self._translate_text(line, src_lang)
                blocks_translated += 1
                md_lines.append(tr)
                if bilingual and tr != line:
                    md_lines.append(f"> *Original:* {line}")
                md_lines.append("")

        dest = output_path or input_path.with_name(f"{input_path.stem}.pt-BR.md")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
        return {
            "format": "pdf->md",
            "output": str(dest),
            "pages": len(reader.pages),
            "blocks_translated": blocks_translated,
        }

    def translate_any(self, input_path: Path, output_path: Path | None = None, src_lang: str = "auto", bilingual: bool = False) -> dict:
        ext = input_path.suffix.lower()
        if ext == ".docx":
            return self.translate_docx(input_path, output_path, src_lang)
        if ext == ".xlsx":
            return self.translate_xlsx(input_path, output_path, src_lang)
        if ext == ".csv":
            return self.translate_csv(input_path, output_path, src_lang)
        if ext == ".epub":
            return self.translate_epub(input_path, output_path, src_lang, bilingual=bilingual)
        if ext == ".pdf":
            return self.translate_pdf(input_path, output_path, src_lang, bilingual=bilingual)
        raise ValueError(f"Formato '{ext}' não suportado pelo tradutor Office/PDF/EPUB.")
