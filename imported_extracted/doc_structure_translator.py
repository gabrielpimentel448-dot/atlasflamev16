"""
Tradutor Estrutural Open-Source para Arquivos Completos:
  - Markdown (.md): protege blocos de código, código inline e URLs
  - JSON de Internacionalização (.json i18n): preserva chaves e placeholders {var} / %s
  - HTML (.html/.xhtml): traduz apenas nós de texto preservando todas as tags
  - EPUB (.epub): descompacta capítulos XHTML, traduz mantendo estrutura e gera novo .epub válido
"""

import argparse
import json
import re
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Callable, List, Tuple

PLACEHOLDER_RE = re.compile(r"(\{[a-zA-Z0-9_.-]+\}|%[sd]|`[^`]+`)")


def protect_tokens(text: str) -> Tuple[str, List[str]]:
    saved: List[str] = []

    def _repl(match: re.Match) -> str:
        idx = len(saved)
        saved.append(match.group(0))
        return f"__KEEP_{idx}__"

    return PLACEHOLDER_RE.sub(_repl, text), saved


def restore_tokens(text: str, saved: List[str]) -> str:
    for idx, token in enumerate(saved):
        text = text.replace(f"__KEEP_{idx}__", token)
    return text


def translate_markdown(md_text: str, translate_fn: Callable[[str], str]) -> str:
    lines = md_text.splitlines(keepends=True)
    out: List[str] = []
    in_code_fence = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_fence = not in_code_fence
            out.append(line)
            continue
        if in_code_fence or not stripped:
            out.append(line)
            continue

        prefix_match = re.match(r"^(\s*(?:#{1,6}\s+|[-*+]\s+|\d+\.\s+|>\s+)?)", line)
        prefix = prefix_match.group(1) if prefix_match else ""
        body = line[len(prefix):]
        ending = "\n" if body.endswith("\n") else ""
        core = body.rstrip("\r\n")

        protected, saved = protect_tokens(core)
        translated = restore_tokens(translate_fn(protected), saved)
        out.append(f"{prefix}{translated}{ending}")

    return "".join(out)


def translate_json_i18n(data: Any, translate_fn: Callable[[str], str]) -> Any:
    if isinstance(data, dict):
        return {k: translate_json_i18n(v, translate_fn) for k, v in data.items()}
    if isinstance(data, list):
        return [translate_json_i18n(item, translate_fn) for item in data]
    if isinstance(data, str) and data.strip():
        protected, saved = protect_tokens(data)
        return restore_tokens(translate_fn(protected), saved)
    return data


class _HTMLTextTranslator(HTMLParser):
    SKIP = {"script", "style", "code", "pre"}

    def __init__(self, translate_fn: Callable[[str], str]):
        super().__init__(convert_charrefs=False)
        self.translate_fn = translate_fn
        self.parts: List[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag.lower() in self.SKIP:
            self.skip_depth += 1
        self.parts.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        if tag.lower() in self.SKIP and self.skip_depth > 0:
            self.skip_depth -= 1
        self.parts.append(f"</{tag}>")

    def handle_startendtag(self, tag, attrs):
        self.parts.append(self.get_starttag_text())

    def handle_data(self, data):
        if self.skip_depth > 0 or not data.strip():
            self.parts.append(data)
            return
        lead = data[: len(data) - len(data.lstrip())]
        trail = data[len(data.rstrip()) :]
        core = data.strip()
        protected, saved = protect_tokens(core)
        translated = restore_tokens(self.translate_fn(protected), saved)
        self.parts.append(f"{lead}{translated}{trail}")

    def handle_comment(self, data):
        self.parts.append(f"<!--{data}-->")

    def handle_decl(self, decl):
        self.parts.append(f"<!{decl}>")

    def handle_pi(self, data):
        self.parts.append(f"<?{data}>")


def translate_html(html_text: str, translate_fn: Callable[[str], str]) -> str:
    parser = _HTMLTextTranslator(translate_fn)
    parser.feed(html_text)
    parser.close()
    return "".join(parser.parts)


def translate_epub(input_epub: Path, output_epub: Path, translate_fn: Callable[[str], str]) -> int:
    chapters_translated = 0
    with zipfile.ZipFile(input_epub, "r") as zin, zipfile.ZipFile(output_epub, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            raw_bytes = zin.read(item.filename)
            if item.filename.lower().endswith((".xhtml", ".html", ".htm")):
                text = raw_bytes.decode("utf-8", errors="replace")
                translated = translate_html(text, translate_fn)
                zout.writestr(item, translated.encode("utf-8"))
                chapters_translated += 1
            else:
                zout.writestr(item, raw_bytes)
    return chapters_translated


def build_translator(engine: str, src: str, tgt: str) -> Callable[[str], str]:
    import sys
    root = Path(__file__).resolve().parents[1]
    if engine == "argos":
        sys.path.append(str(root / "02_argos_offline"))
        from argos_offline_translator import translate_offline
        return lambda text: translate_offline(text, src, tgt)
    if engine == "ollama":
        sys.path.append(str(root / "06_local_llm_translator"))
        from ollama_ltengine_client import LocalLLMTranslator
        cli = LocalLLMTranslator(backend="ollama")
        return lambda text: cli.translate(text, src, tgt)
    raise ValueError("Engine suportada: argos ou ollama")


def main():
    parser = argparse.ArgumentParser(description="Tradutor Estrutural (.md, .json, .html, .epub)")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--engine", choices=["argos", "ollama"], default="argos")
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    args = parser.parse_args()

    in_path, out_path = Path(args.input), Path(args.output)
    fn = build_translator(args.engine, args.src, args.tgt)
    ext = in_path.suffix.lower()

    if ext == ".md":
        out_path.write_text(translate_markdown(in_path.read_text(encoding="utf-8"), fn), encoding="utf-8")
    elif ext == ".json":
        obj = json.loads(in_path.read_text(encoding="utf-8"))
        out_path.write_text(json.dumps(translate_json_i18n(obj, fn), ensure_ascii=False, indent=2), encoding="utf-8")
    elif ext in (".html", ".xhtml", ".htm"):
        out_path.write_text(translate_html(in_path.read_text(encoding="utf-8"), fn), encoding="utf-8")
    elif ext == ".epub":
        count = translate_epub(in_path, out_path, fn)
        print(f"[EPUB] {count} capítulos traduzidos em {out_path}")
    else:
        raise ValueError(f"Extensão não suportada: {ext}")
    print(f"[DocTranslator] Arquivo salvo em {out_path}")


if __name__ == "__main__":
    main()
