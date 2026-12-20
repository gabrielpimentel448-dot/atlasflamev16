"""
AtlasFlame TMX 1.4b Exchange (Translation Memory eXchange — padrão OASIS/LISA):
Permite importar e exportar Memórias de Tradução compatíveis com OmegaT, SDL Trados,
MemoQ, Smartcat e Subtitle Edit diretamente a partir do banco SQLite/Memória Vetorial do AtlasFlame.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

from atlasflame.core.languages import normalize_lang_code

XML_LANG_ATTR = "{http://www.w3.org/XML/1998/namespace}lang"


def _to_bcp47(code: str) -> str:
    norm = normalize_lang_code(code)
    mapping = {
        "pt": "pt-BR",
        "zh": "zh-CN",
        "zh-tw": "zh-TW",
        "en": "en-US",
        "es": "es-ES",
        "ja": "ja-JP",
        "ko": "ko-KR",
        "fr": "fr-FR",
        "de": "de-DE",
        "ru": "ru-RU",
    }
    return mapping.get(norm, norm)


def export_tmx(entries: list[dict], output_path: Path, srclang: str = "*all*") -> dict:
    """
    Gera arquivo XML TMX 1.4b válido.
    Cada entrada deve conter: src_lang, tgt_lang (opcional, padrão 'pt'), src_text/src, tgt_text/tgt.
    """
    tmx = ET.Element("tmx", {"version": "1.4"})
    ET.SubElement(
        tmx,
        "header",
        {
            "creationtool": "AtlasFlame AI",
            "creationtoolversion": "3.0.0",
            "datatype": "PlainText",
            "segtype": "sentence",
            "adminlang": "pt-BR",
            "srclang": srclang,
            "o-tmf": "AtlasFlame-TM",
            "creationdate": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        },
    )
    body = ET.SubElement(tmx, "body")

    written = 0
    for item in entries:
        src_text = str(item.get("src_text") or item.get("src") or "").strip()
        tgt_text = str(item.get("tgt_text") or item.get("tgt") or "").strip()
        if not src_text or not tgt_text:
            continue
        src_lang = _to_bcp47(str(item.get("src_lang", "en")))
        tgt_lang = _to_bcp47(str(item.get("tgt_lang", "pt")))

        tu = ET.SubElement(body, "tu")
        if item.get("engine"):
            prop = ET.SubElement(tu, "prop", {"type": "x-atlasflame-engine"})
            prop.text = str(item["engine"])

        tuv_src = ET.SubElement(tu, "tuv", {XML_LANG_ATTR: src_lang})
        ET.SubElement(tuv_src, "seg").text = src_text

        tuv_tgt = ET.SubElement(tu, "tuv", {XML_LANG_ATTR: tgt_lang})
        ET.SubElement(tuv_tgt, "seg").text = tgt_text
        written += 1

    ET.indent(tmx, space="  ")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    xml_bytes = ET.tostring(tmx, encoding="utf-8", xml_declaration=True)
    output_path.write_bytes(xml_bytes)
    return {"format": "TMX 1.4b", "output": str(output_path), "units_exported": written}


def import_tmx(input_path: Path, target_lang: str = "pt") -> list[dict[str, str]]:
    """Lê um arquivo TMX 1.4b e extrai pares (src_lang, tgt_lang, src_text, tgt_text)."""
    tree = ET.parse(str(input_path))
    root = tree.getroot()
    body = root.find("body")
    if body is None:
        return []

    tgt_norm = normalize_lang_code(target_lang)
    pairs: list[dict[str, str]] = []

    for tu in body.findall("tu"):
        tuvs: list[tuple[str, str]] = []
        for tuv in tu.findall("tuv"):
            lang = tuv.attrib.get(XML_LANG_ATTR) or tuv.attrib.get("lang") or "auto"
            seg = tuv.find("seg")
            if seg is not None:
                seg_text = "".join(seg.itertext()).strip()
                if seg_text:
                    tuvs.append((normalize_lang_code(lang.split("-")[0] if not lang.lower().startswith("zh-tw") else "zh-tw"), seg_text))

        if len(tuvs) < 2:
            continue

        # Identifica qual TUV é o alvo (pt) e qual é a origem
        tgt_pair = next((p for p in tuvs if p[0] == tgt_norm), None)
        if tgt_pair:
            src_pair = next((p for p in tuvs if p is not tgt_pair), tuvs[0])
        else:
            src_pair, tgt_pair = tuvs[0], tuvs[1]

        pairs.append({
            "engine": "tmx_import",
            "src_lang": src_pair[0],
            "tgt_lang": tgt_pair[0],
            "src_text": src_pair[1],
            "tgt_text": tgt_pair[1],
        })

    return pairs
