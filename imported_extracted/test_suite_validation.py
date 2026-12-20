"""
Suíte de Validação Automatizada v3 — Open-Source AI Translation & Training Suite.
"""

import ast
import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(rel_path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestOpenSourceTranslationSuiteV4(unittest.TestCase):
    def test_01_all_python_files_valid_ast(self):
        py_files = sorted(ROOT.rglob("*.py"))
        self.assertGreaterEqual(len(py_files), 21)
        for py in py_files:
            ast.parse(py.read_text(encoding="utf-8"), filename=str(py))

    def test_02_catalog_integrity_and_dashboard(self):
        explorer = load_module("catalog/catalog_explorer.py", "catalog_explorer")
        data = explorer.load_catalog()
        self.assertGreaterEqual(len(data["projects"]), 46)
        cats = set(data["categories"])
        for p in data["projects"]:
            self.assertIn(p["category"], cats)
            self.assertTrue(p["github"].startswith("https://github.com/"))

        stats = explorer.summarize_catalog(data["projects"])
        self.assertGreaterEqual(stats["trainable_projects"], 16)
        dashboard = (ROOT / "catalog" / "dashboard.html").read_text(encoding="utf-8")
        self.assertIn("HY-MT1.5", dashboard)

    def test_03_parallel_corpus_cleaner_and_sharegpt_export(self):
        prep = load_module("13_dataset_cleaner_and_builder/prepare_parallel_corpus.py", "prep")
        sample = ROOT / "15_training_configs_opennmt_marian" / "sample_parallel_en_pt.jsonl"
        cleaned, stats = prep.clean_corpus(prep.load_parallel_pairs(sample))
        self.assertEqual(stats["dropped_duplicates"], 1)
        self.assertEqual(stats["dropped_empty_or_length"], 1)
        self.assertEqual(stats["kept"], 12)

        with tempfile.TemporaryDirectory() as tmp:
            counts = prep.split_and_export(cleaned, Path(tmp))
            self.assertEqual(sum(counts.values()), 12)
            self.assertTrue((Path(tmp) / "train_sharegpt.json").exists())

    def test_04_subtitle_srt_vtt_roundtrip(self):
        sub = load_module("07_subtitle_srt_vtt_translator/subtitle_ai_translator.py", "sub")
        sample_srt = (
            "1\n00:00:01,250 --> 00:00:03,800\nHello world!\n\n"
            "2\n00:00:04,000 --> 00:00:06,500\nOpen-source translation is awesome.\n"
        )
        is_vtt, cues = sub.parse_subtitles(sample_srt)
        self.assertFalse(is_vtt)
        self.assertEqual(len(cues), 2)
        vtt_out = sub.render_subtitles(cues, as_vtt=True)
        self.assertTrue(vtt_out.startswith("WEBVTT"))
        self.assertIn("00:00:01.250 --> 00:00:03.800", vtt_out)

    def test_05_evaluation_metrics(self):
        ev = load_module("14_evaluation_bleu_chrf_comet/evaluate_translations.py", "ev")
        res = ev.compute_lexical_metrics(["Olá mundo aberto"], ["Olá mundo aberto"])
        self.assertEqual(res["num_segments"], 1)

    def test_06_browser_extension_mv3_manifest(self):
        ext_dir = ROOT / "19_browser_extension_mv3"
        manifest = json.loads((ext_dir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["manifest_version"], 3)
        for required in ("background.js", "content_script.js", "popup.html", "popup.js"):
            self.assertTrue((ext_dir / required).exists(), f"Faltando {required}")

    def test_07_document_structure_translator_md_json_html_epub(self):
        doc = load_module("20_document_markdown_html_epub_translator/doc_structure_translator.py", "doc")
        dummy_tr = lambda s: f"[PT]{s}"

        md = "# Title\nUse `pip install` now.\n```python\nprint('keep')\n```\n"
        md_out = doc.translate_markdown(md, dummy_tr)
        self.assertIn("```python\nprint('keep')\n```", md_out)
        self.assertIn("`pip install`", md_out)

        i18n = {"welcome": "Hello {user}!", "nested": {"count": "Total: %d"}}
        i18n_out = doc.translate_json_i18n(i18n, dummy_tr)
        self.assertIn("{user}", i18n_out["welcome"])
        self.assertIn("%d", i18n_out["nested"]["count"])

        html_out = doc.translate_html("<div><p>Hello</p><script>const x=1;</script></div>", dummy_tr)
        self.assertIn("<p>[PT]Hello</p>", html_out)
        self.assertIn("<script>const x=1;</script>", html_out)

        with tempfile.TemporaryDirectory() as tmp:
            in_epub = Path(tmp) / "book.epub"
            out_epub = Path(tmp) / "book_pt.epub"
            with zipfile.ZipFile(in_epub, "w") as zf:
                zf.writestr("mimetype", "application/epub+zip")
                zf.writestr("OEBPS/ch1.xhtml", "<html><body><p>Chapter One</p></body></html>")
            count = doc.translate_epub(in_epub, out_epub, dummy_tr)
            self.assertEqual(count, 1)
            with zipfile.ZipFile(out_epub, "r") as zf:
                ch1 = zf.read("OEBPS/ch1.xhtml").decode("utf-8")
                self.assertIn("[PT]Chapter One", ch1)

    def test_08_hunyuan_prompt_builder(self):
        hy = load_module("18_hunyuan_mt_and_glossary/hunyuan_mt_translator.py", "hy")
        prompt = hy.HunyuanMTTranslator.build_prompt(
            "Open the gate.",
            target_language="Portuguese",
            glossary={"gate": "portal"},
            context="The guild arrived.",
            preserve_format_tags=True,
        )
        self.assertIn("gate => portal", prompt)
        self.assertIn("The guild arrived.", prompt)
        self.assertIn("Portuguese", prompt)


    def test_09_translategemma_chunking_and_seedx_prompt(self):
        tg = load_module("23_translategemma_and_seedx/translategemma_seedx_translator.py", "tg")
        long_text = " ".join(["word"] * 235)
        chunks = tg.smart_word_chunks(long_text, max_words=100)
        self.assertEqual(len(chunks), 3)
        self.assertTrue(all(len(c.split()) <= 100 for c in chunks))
        raw_p = tg.SeedX7BTranslator.build_raw_prompt("Hello world", "pt")
        self.assertTrue(raw_p.endswith("<pt>"))

    def test_10_realtime_speech_local_agreement_and_vtt(self):
        sp = load_module("24_realtime_audio_whisper_simul/realtime_speech_translator.py", "sp")
        buf = sp.LocalAgreementBuffer()
        self.assertEqual(buf.update("Hello open source"), "")
        self.assertEqual(buf.update("Hello open source world"), "Hello open source")
        self.assertEqual(buf.flush(), "world")
        self.assertEqual(sp.format_timestamp(65.25, vtt=True), "00:01:05.250")

    def test_11_adaptive_tm_sqlite_wal_and_export(self):
        tm_mod = load_module("25_adaptive_tm_and_pdf_ocr/adaptive_tm_pdf_ocr.py", "tm_mod")
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "tm.sqlite3"
            tm = tm_mod.AdaptiveTranslationMemory(str(db))
            tm.learn("Open-source AI translation engine", "Motor de tradução de IA código aberto")
            self.assertEqual(tm.exact_lookup("Open-source AI translation engine"), "Motor de tradução de IA código aberto")
            fuzzy = tm.fuzzy_lookup("Open-source AI translation engines", min_score=0.8)
            self.assertEqual(len(fuzzy), 1)
            out_jsonl = Path(tmp) / "tm_export.jsonl"
            count = tm.export_training_jsonl(str(out_jsonl))
            self.assertEqual(count, 1)
            tm.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
