"""
Gerenciador Avançado de Glossário Multilíngue v3.0:
- Suporte a termos exatos, regras regex ("regex": {"padrão": "substituição"}) e lock de entidades
- Preservação de capitalização em línguas latinas (Inglês/Espanhol -> PT-BR)
- Hot-reload automático quando o arquivo JSON é editado em disco
- Proteção robusta de tags de legendas (<i>, <b>, <font ...>, ASS {\an8}, {\pos(...)})
"""

from __future__ import annotations

import json
import re
import threading
from pathlib import Path

from atlasflame.core.languages import normalize_lang_code

TAG_PATTERN = re.compile(r"(<[^>]+>|\{\\[^}]+\})")


class GlossaryManager:
    def __init__(self, glossary_path: str | Path | None = None) -> None:
        self.path: Path | None = Path(glossary_path) if glossary_path else None
        self.terms_by_lang: dict[str, dict[str, str]] = {}
        self.regex_rules: list[tuple[re.Pattern[str], str]] = []
        self._last_mtime: float = 0.0
        self._lock = threading.Lock()
        if self.path:
            self.load(self.path)

    def load(self, path: Path) -> None:
        if not path.exists():
            return
        with self._lock:
            self.path = path
            self._last_mtime = path.stat().st_mtime
            data = json.loads(path.read_text(encoding="utf-8"))
            self.terms_by_lang.clear()
            self.regex_rules.clear()

            if data and all(isinstance(v, str) for v in data.values()):
                self.terms_by_lang["global"] = dict(data)
            else:
                for lang, mapping in data.items():
                    if lang == "regex" and isinstance(mapping, dict):
                        for pat, repl in mapping.items():
                            self.regex_rules.append((re.compile(pat), str(repl)))
                    elif isinstance(mapping, dict):
                        key = normalize_lang_code(lang) if lang != "global" else "global"
                        self.terms_by_lang[key] = dict(mapping)

    def reload_if_changed(self) -> bool:
        if not self.path or not self.path.exists():
            return False
        mtime = self.path.stat().st_mtime
        if mtime > self._last_mtime:
            self.load(self.path)
            return True
        return False

    def add_term(self, lang: str, source: str, target: str, persist: bool = False) -> None:
        key = normalize_lang_code(lang) if lang != "global" else "global"
        with self._lock:
            self.terms_by_lang.setdefault(key, {})[source] = target
            if persist and self.path:
                payload = dict(self.terms_by_lang)
                if self.regex_rules:
                    payload["regex"] = {p.pattern: r for p, r in self.regex_rules}
                self.path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
                self._last_mtime = self.path.stat().st_mtime

    def get_terms(self, src_lang: str) -> dict[str, str]:
        self.reload_if_changed()
        norm = normalize_lang_code(src_lang)
        with self._lock:
            merged: dict[str, str] = {}
            merged.update(self.terms_by_lang.get("global", {}))
            merged.update(self.terms_by_lang.get(norm, {}))
            return merged

    def match_terms(self, text: str, src_lang: str) -> dict[str, str]:
        terms = self.get_terms(src_lang)
        found: dict[str, str] = {}
        text_lower = text.lower()
        for src, tgt in terms.items():
            if src in text or src.lower() in text_lower:
                found[src] = tgt
        return found

    @staticmethod
    def _match_case(matched_text: str, replacement: str) -> str:
        if matched_text.isupper() and len(matched_text) > 1:
            return replacement.upper()
        if matched_text[:1].isupper() and replacement[:1].islower():
            return replacement[:1].upper() + replacement[1:]
        return replacement

    def enforce_post_translation(self, original_text: str, translated_text: str, src_lang: str) -> str:
        matched = self.match_terms(original_text, src_lang)
        result = translated_text
        for src, tgt in sorted(matched.items(), key=lambda kv: len(kv[0]), reverse=True):
            if src in result:
                result = result.replace(src, tgt)
            elif src.isascii():
                pat = re.compile(rf"\b{re.escape(src)}\b", flags=re.IGNORECASE)
                result = pat.sub(lambda m: self._match_case(m.group(0), tgt), result)

        with self._lock:
            for pattern, repl in self.regex_rules:
                result = pattern.sub(repl, result)
        return result


def strip_and_store_tags(text: str) -> tuple[str, list[tuple[str, str]]]:
    tokens: list[tuple[str, str]] = []

    def _repl(match: re.Match[str]) -> str:
        placeholder = f"__TAG{len(tokens)}__"
        tokens.append((placeholder, match.group(0)))
        return placeholder

    clean = TAG_PATTERN.sub(_repl, text)
    return clean, tokens


def restore_tags(text: str, tokens: list[tuple[str, str]]) -> str:
    restored = text
    for placeholder, original_tag in tokens:
        restored = restored.replace(placeholder, original_tag)
    return restored


def has_unrestored_placeholders(text: str) -> bool:
    return bool(re.search(r"__TAG\d+__", text))
