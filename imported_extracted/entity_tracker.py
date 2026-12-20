"""
AtlasFlame Entity & Character Consistency Engine:
Mantém consistência absoluta de nomes próprios, personagens, seitas, habilidades,
títulos e honoríficos ao longo de capítulos de livros, webnovels e episódios de séries/legendas.
- Registra entidades canônicas (source -> target + categoria + aliases)
- Injeta automaticamente entidades detectadas no glossário da requisição atual
- Audita textos/legendas traduzidas sinalizando desvios de consistência (drift)
- Persiste a Bíblia de Entidades do projeto em JSON.
"""

from __future__ import annotations

import json
import re
import threading
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class EntityRecord:
    source: str
    target: str
    category: str = "character"  # character, location, rank, skill, organization, term
    src_lang: str = "auto"
    notes: str = ""
    occurrences: int = 0
    aliases: list[str] = field(default_factory=list)


class EntityConsistencyTracker:
    def __init__(self, store_path: Path | None = None) -> None:
        self.store_path = store_path
        self._lock = threading.Lock()
        self.entities: dict[str, EntityRecord] = {}
        if store_path and store_path.exists():
            self.load(store_path)

    def load(self, path: Path) -> None:
        data = json.loads(path.read_text(encoding="utf-8"))
        with self._lock:
            self.entities.clear()
            for item in data.get("entities", []):
                rec = EntityRecord(**item)
                self.entities[rec.source] = rec

    def save(self, path: Path | None = None) -> Path | None:
        target = path or self.store_path
        if not target:
            return None
        target.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            payload = {
                "version": "3.0",
                "total_entities": len(self.entities),
                "entities": [asdict(r) for r in self.entities.values()],
            }
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return target

    def register(
        self,
        source: str,
        target: str,
        category: str = "character",
        src_lang: str = "auto",
        notes: str = "",
        aliases: list[str] | None = None,
        persist: bool = True,
    ) -> EntityRecord:
        s, t = source.strip(), target.strip()
        with self._lock:
            rec = EntityRecord(
                source=s,
                target=t,
                category=category,
                src_lang=src_lang,
                notes=notes,
                aliases=list(aliases or []),
            )
            self.entities[s] = rec
        if persist:
            self.save()
        return rec

    def match_in_text(self, text: str) -> dict[str, str]:
        """Retorna dicionário {termo_origem: tradução_canônica} de todas as entidades presentes."""
        matched: dict[str, str] = {}
        low = text.lower()
        with self._lock:
            for rec in self.entities.values():
                forms = [rec.source] + rec.aliases
                for form in forms:
                    if not form:
                        continue
                    if form in text or (form.isascii() and form.lower() in low):
                        matched[form] = rec.target
                        rec.occurrences += 1
        return matched

    def enforce(self, original: str, translated: str) -> tuple[str, list[str]]:
        """
        Verifica se entidades presentes no texto original foram respeitadas na tradução.
        Substitui termos originais vazados e retorna (texto_corrigido, lista_de_avisos_drift).
        """
        matched = self.match_in_text(original)
        out = translated
        drifts: list[str] = []

        for src_form, canon_tgt in sorted(matched.items(), key=lambda kv: len(kv[0]), reverse=True):
            if src_form in out and src_form != canon_tgt:
                out = out.replace(src_form, canon_tgt)
            elif src_form.isascii() and src_form.lower() != canon_tgt.lower():
                pat = re.compile(rf"\b{re.escape(src_form)}\b", flags=re.IGNORECASE)
                if pat.search(out):
                    out = pat.sub(canon_tgt, out)

            if canon_tgt.lower() not in out.lower():
                drifts.append(f"Entidade '{src_form}' -> esperado '{canon_tgt}' não encontrado na saída.")

        return out, drifts

    def summary(self) -> dict:
        with self._lock:
            by_cat: dict[str, int] = {}
            for r in self.entities.values():
                by_cat[r.category] = by_cat.get(r.category, 0) + 1
            return {
                "total_entities": len(self.entities),
                "by_category": by_cat,
                "entities": [asdict(r) for r in self.entities.values()],
            }
