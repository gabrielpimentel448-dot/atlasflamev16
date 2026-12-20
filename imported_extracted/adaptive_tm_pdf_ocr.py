"""
Memória de Tradução Adaptativa (SQLite WAL, inspirada no ModernMT) + Pipeline de PDF / OCR:
  1) AdaptiveTranslationMemory:
     - Salva pares corrigidos por domínio e idioma
     - Busca exata em O(1) via índice SQLite + busca aproximada (fuzzy match) por similaridade
     - Exporta memória para .jsonl (pronta para treinar NLLB/LoRA com suas próprias correções!)
  2) translate_pdf_text_blocks:
     - Extrai texto por página com pypdf e gera relatório bilíngue Markdown/TXT preservando paginação.
"""

import argparse
import difflib
import json
import sqlite3
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple


class AdaptiveTranslationMemory:
    def __init__(self, db_path: str = "./adaptive_tm.sqlite3"):
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tm_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                src_lang TEXT NOT NULL,
                tgt_lang TEXT NOT NULL,
                domain TEXT NOT NULL DEFAULT 'geral',
                source_text TEXT NOT NULL,
                target_text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(src_lang, tgt_lang, domain, source_text)
            );
            """
        )
        self.conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_tm_lookup ON tm_entries(src_lang, tgt_lang, domain, source_text);"
        )
        self.conn.commit()

    def learn(
        self, source_text: str, target_text: str, src_lang: str = "en", tgt_lang: str = "pt", domain: str = "geral"
    ) -> None:
        self.conn.execute(
            """
            INSERT INTO tm_entries (src_lang, tgt_lang, domain, source_text, target_text)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(src_lang, tgt_lang, domain, source_text)
            DO UPDATE SET target_text = excluded.target_text;
            """,
            (src_lang, tgt_lang, domain, source_text.strip(), target_text.strip()),
        )
        self.conn.commit()

    def exact_lookup(
        self, source_text: str, src_lang: str = "en", tgt_lang: str = "pt", domain: str = "geral"
    ) -> Optional[str]:
        row = self.conn.execute(
            "SELECT target_text FROM tm_entries WHERE src_lang=? AND tgt_lang=? AND domain=? AND source_text=?;",
            (src_lang, tgt_lang, domain, source_text.strip()),
        ).fetchone()
        return row[0] if row else None

    def fuzzy_lookup(
        self,
        source_text: str,
        src_lang: str = "en",
        tgt_lang: str = "pt",
        domain: str = "geral",
        min_score: float = 0.72,
        top_k: int = 3,
    ) -> List[Dict[str, object]]:
        rows = self.conn.execute(
            "SELECT source_text, target_text FROM tm_entries WHERE src_lang=? AND tgt_lang=? AND domain=?;",
            (src_lang, tgt_lang, domain),
        ).fetchall()
        scored: List[Tuple[float, str, str]] = []
        q = source_text.strip().lower()
        for src, tgt in rows:
            score = difflib.SequenceMatcher(None, q, src.lower()).ratio()
            if score >= min_score:
                scored.append((score, src, tgt))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            {"score": round(sc, 4), "source": s, "target": t}
            for sc, s, t in scored[:top_k]
        ]

    def export_training_jsonl(self, output_jsonl: str, src_lang: str = "en", tgt_lang: str = "pt") -> int:
        rows = self.conn.execute(
            "SELECT source_text, target_text, domain FROM tm_entries WHERE src_lang=? AND tgt_lang=?;",
            (src_lang, tgt_lang),
        ).fetchall()
        out = Path(output_jsonl)
        with out.open("w", encoding="utf-8") as f:
            for src, tgt, dom in rows:
                f.write(json.dumps({"source": src, "target": tgt, "domain": dom}, ensure_ascii=False) + "\n")
        return len(rows)

    def close(self) -> None:
        self.conn.close()


def translate_pdf_to_bilingual_markdown(
    pdf_path: str,
    output_md: str,
    translate_fn: Callable[[str], str],
) -> int:
    from pypdf import PdfReader

    reader = PdfReader(pdf_path)
    out_sections: List[str] = [f"# Tradução Bilíngue — {Path(pdf_path).name}\n"]
    for idx, page in enumerate(reader.pages, start=1):
        raw_text = (page.extract_text() or "").strip()
        if not raw_text:
            continue
        translated = translate_fn(raw_text)
        out_sections.append(f"## Página {idx}\n\n### Original\n{raw_text}\n\n### Tradução\n{translated}\n")
    Path(output_md).write_text("\n---\n".join(out_sections), encoding="utf-8")
    return len(reader.pages)


def main():
    parser = argparse.ArgumentParser(description="Memória de Tradução Adaptativa (SQLite) & PDF Bilíngue")
    parser.add_argument("--db", default="./adaptive_tm.sqlite3")
    parser.add_argument("--learn-src", default=None)
    parser.add_argument("--learn-tgt", default=None)
    parser.add_argument("--query", default=None)
    parser.add_argument("--export-jsonl", default=None)
    args = parser.parse_args()

    tm = AdaptiveTranslationMemory(args.db)
    try:
        if args.learn_src and args.learn_tgt:
            tm.learn(args.learn_src, args.learn_tgt)
            print("[TM] Par salvo na memória adaptativa.")
        if args.query:
            print("Exata:", tm.exact_lookup(args.query))
            print("Aproximadas:", json.dumps(tm.fuzzy_lookup(args.query), ensure_ascii=False, indent=2))
        if args.export_jsonl:
            n = tm.export_training_jsonl(args.export_jsonl)
            print(f"[TM] {n} pares exportados para {args.export_jsonl}")
    finally:
        tm.close()


if __name__ == "__main__":
    main()
