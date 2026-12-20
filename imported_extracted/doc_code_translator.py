"""
AtlasFlame Document & Source-Code Translator:
Traduz arquivos .txt, .md, .json e comentários de código-fonte (.py, .js, .ts, .cpp, .go)
para Português do Brasil preservando intacta a sintaxe do código, blocos ```code``` e chaves JSON.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from atlasflame.engines.orchestrator import AtlasFlameOrchestrator

LINE_COMMENT_RE = {
    ".py": re.compile(r"^(\s*#\s*)(.+)$"),
    ".sh": re.compile(r"^(\s*#\s*)(.+)$"),
    ".js": re.compile(r"^(\s*//\s*)(.+)$"),
    ".ts": re.compile(r"^(\s*//\s*)(.+)$"),
    ".cpp": re.compile(r"^(\s*//\s*)(.+)$"),
    ".c": re.compile(r"^(\s*//\s*)(.+)$"),
    ".go": re.compile(r"^(\s*//\s*)(.+)$"),
}


class AtlasFlameDocCodeTranslator:
    def __init__(self, orchestrator: AtlasFlameOrchestrator) -> None:
        self.orchestrator = orchestrator

    def translate_markdown(self, content: str, src_lang: str = "auto") -> str:
        lines = content.splitlines()
        out: list[str] = []
        in_fence = False

        for line in lines:
            stripped = line.strip()
            if stripped.startswith("```"):
                in_fence = not in_fence
                out.append(line)
                continue
            if in_fence or not stripped or stripped.startswith("---"):
                out.append(line)
                continue

            m = re.match(r"^(\s*(?:#+\s+|[-*+]\s+|\d+\.\s+|>\s+)?)(.+)$", line)
            if m:
                prefix, body = m.group(1), m.group(2)
                tr = self.orchestrator.translate(body, src_lang=src_lang).translated_text
                out.append(f"{prefix}{tr}")
            else:
                out.append(line)
        return "\n".join(out) + ("\n" if content.endswith("\n") else "")

    def translate_code_comments(self, content: str, suffix: str, src_lang: str = "auto") -> str:
        pat = LINE_COMMENT_RE.get(suffix.lower())
        if not pat:
            return self.translate_markdown(content, src_lang=src_lang)

        out: list[str] = []
        for line in content.splitlines():
            if line.startswith("#!"):
                out.append(line)
                continue
            m = pat.match(line)
            if m:
                prefix, comment_body = m.group(1), m.group(2)
                tr = self.orchestrator.translate(comment_body, src_lang=src_lang).translated_text
                out.append(f"{prefix}{tr}")
            else:
                out.append(line)
        return "\n".join(out) + ("\n" if content.endswith("\n") else "")

    def translate_json_values(self, obj: object, src_lang: str = "auto") -> object:
        if isinstance(obj, str):
            return self.orchestrator.translate(obj, src_lang=src_lang).translated_text if obj.strip() else obj
        if isinstance(obj, list):
            return [self.translate_json_values(x, src_lang=src_lang) for x in obj]
        if isinstance(obj, dict):
            return {k: self.translate_json_values(v, src_lang=src_lang) for k, v in obj.items()}
        return obj

    def translate_file(self, input_path: Path, output_path: Path | None = None, src_lang: str = "auto") -> Path:
        suffix = input_path.suffix.lower()
        text = input_path.read_text(encoding="utf-8")

        if suffix == ".json":
            data = json.loads(text)
            translated_obj = self.translate_json_values(data, src_lang=src_lang)
            result = json.dumps(translated_obj, ensure_ascii=False, indent=2) + "\n"
        elif suffix in LINE_COMMENT_RE:
            result = self.translate_code_comments(text, suffix=suffix, src_lang=src_lang)
        else:
            result = self.translate_markdown(text, src_lang=src_lang)

        dest = output_path or input_path.with_name(f"{input_path.stem}.pt-BR{input_path.suffix}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(result, encoding="utf-8")
        return dest
