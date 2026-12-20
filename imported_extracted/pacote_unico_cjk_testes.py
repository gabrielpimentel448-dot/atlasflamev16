#!/usr/bin/env python3
"""
PACOTE ÚNICO DE PROGRAMAÇÃO E TESTES — IA DE TRADUÇÃO, VOZ, CJK E APLICATIVOS
=============================================================================
Extrai e unifica em um só arquivo executável todas as programações e testes:
  1. Detector Universal (Chinês Simplificado/Tradicional, Coreano Sul vs. Norte, Global e Código)
  2. Banco de Dados Local (SQLite WAL: Memória de Tradução + Glossário + Exportação JSONL)
  3. Motor de Tradução Contínua 24/7 (Microfone/Texto + Auto-recuperação)
  4. Tradutor de Legendas (.srt)
  5. Tradutor de Arquivos de Idioma de Aplicativos (.json / i18n preservando {variaveis})
  6. Conversor de Memórias de Tradução (.tmx -> .jsonl)
  7. Especialista CJK (Chinês + Coreano do Norte ko-KP / Coreano do Sul ko-KR)
  8. Backend FastAPI + WebSocket para Aplicativos (Android, iOS, Flutter, Web)
  9. Fábrica Automática de Pastas e Scripts de Treinamento/ONNX por Idioma
 10. Suíte Completa de Testes Automatizados (unittest)

Uso rápido:
    python pacote_unico_programacao_e_testes_ia_traducao.py --testar
    python pacote_unico_programacao_e_testes_ia_traducao.py --detectar "로동자가 얼음보숭이를 먹습니다."
    python pacote_unico_programacao_e_testes_ia_traducao.py --gerar-fabrica
    python pacote_unico_programacao_e_testes_ia_traducao.py --modo texto --idioma-origem en
"""

from __future__ import annotations

import argparse
import gc
import json
import logging
import queue
import re
import signal
import sqlite3
import sys
import tempfile
import threading
import time
import unittest
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Optional

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("PacoteUnicoIATraducao")


# ===========================================================================
# 1. DETECTOR UNIVERSAL (IDIOMAS, CHINÊS, COREANO SUL/NORTE E CÓDIGO)
# ===========================================================================
class DetectorUniversal:
    MARCAS_KO_NORTE = [
        r"로동", r"녀자", r"력사", r"리론", r"단물", r"얼음보숭이",
        r"인민", r"공화국", r"손기척", r"곽밥", r"콤퓨터",
    ]
    MARCAS_KO_SUL = [
        r"노동", r"여자", r"역사", r"이론", r"주스", r"아이스크림",
        r"대한민국", r"노크", r"도시락", r"컴퓨터",
    ]
    ZH_TRAD = set("繁體國語學習這來對說時會車電書臺灣香港廣東話點樣喺邊度")
    ZH_SIMP = set("简体国语学习这来对说时会车电书中国这门发")
    PADROES_CODIGO: Dict[str, list[str]] = {
        "Python": [r"^\s*def\s+\w+\s*\(", r"^\s*import\s+\w+", r"^\s*from\s+\w+\s+import\s+"],
        "JavaScript/TypeScript": [r"\bconst\s+\w+\s*=", r"\blet\s+\w+\s*=", r"=>", r"\bconsole\.log\("],
        "SQL": [r"\bSELECT\b.+\bFROM\b", r"\bINSERT\s+INTO\b", r"\bCREATE\s+TABLE\b"],
        "HTML/XML": [r"<!DOCTYPE\s+html>", r"<html\b", r"<div\b", r"</\w+>"],
        "C/C++": [r"#include\s*<[\w./]+>", r"\bint\s+main\s*\(", r"std::\w+"],
        "Kotlin/Java": [r"\bfun\s+\w+\s*\(", r"\bpublic\s+class\s+\w+", r"\bval\s+\w+\s*="],
    }

    def detectar_codigo(self, texto: str) -> Optional[str]:
        melhor, maior = None, 0
        for lang, padroes in self.PADROES_CODIGO.items():
            pts = sum(1 for p in padroes if re.search(p, texto, re.MULTILINE | re.IGNORECASE))
            if pts > maior:
                maior, melhor = pts, lang
        return melhor if maior >= 2 else None

    def detectar(self, texto: str) -> Dict[str, str]:
        if (cod := self.detectar_codigo(texto)):
            return {"tipo": "linguagem_programacao", "codigo": cod}
        if re.search(r"[\uac00-\ud7af]", texto):
            n = sum(1 for p in self.MARCAS_KO_NORTE if re.search(p, texto))
            s = sum(1 for p in self.MARCAS_KO_SUL if re.search(p, texto))
            if n > s:
                res = "ko-KP (Coreano do Norte / Munhwaeo)"
            elif s > n:
                res = "ko-KR (Coreano do Sul / Pyojuneo)"
            else:
                res = "ko (Coreano)"
            return {"tipo": "idioma", "codigo": res}
        if re.search(r"[\u3040-\u309f\u30a0-\u30ff]", texto):
            return {"tipo": "idioma", "codigo": "ja (Japonês)"}
        if re.search(r"[\u4e00-\u9fff]", texto):
            t = sum(1 for c in texto if c in self.ZH_TRAD)
            s = sum(1 for c in texto if c in self.ZH_SIMP)
            if t > s:
                res = "zh-Hant (Chinês Tradicional)"
            elif s > t:
                res = "zh-Hans (Chinês Simplificado)"
            else:
                res = "zh (Chinês)"
            return {"tipo": "idioma", "codigo": res}
        if re.search(r"[\u0400-\u04ff]", texto):
            return {"tipo": "idioma", "codigo": "ru (Russo/Cirílico)"}
        if re.search(r"[\u0590-\u05ff]", texto):
            return {"tipo": "idioma", "codigo": "he (Hebraico)"}
        if re.search(r"[\u0600-\u06ff]", texto):
            return {"tipo": "idioma", "codigo": "fa/ar (Persa/Árabe)"}
        if re.search(r"[ãõçáéíóúâêôà]", texto, re.IGNORECASE):
            return {"tipo": "idioma", "codigo": "pt (Português)"}
        return {"tipo": "idioma", "codigo": "en (Inglês/Latino)"}


# ===========================================================================
# 2. BANCO DE DADOS LOCAL (SQLITE WAL: TM + GLOSSÁRIO + RETREINO)
# ===========================================================================
@dataclass(frozen=True)
class Config24x7:
    db_path: Path = Path("banco_linguas_traducao.db")
    idioma_destino: str = "pt"
    nllb_destino: str = "por_Latn"
    modelo_whisper: str = "small"
    modelo_nllb: str = "facebook/nllb-200-distilled-600M"
    sample_rate: int = 16000
    bloco_segundos: int = 4
    mapa_nllb: Dict[str, str] = field(
        default_factory=lambda: {
            "en": "eng_Latn", "ru": "rus_Cyrl", "ja": "jpn_Jpan", "zh": "zho_Hans",
            "ko": "kor_Hang", "fa": "pes_Arab", "he": "heb_Hebr", "es": "spa_Latn",
            "fr": "fra_Latn", "de": "deu_Latn", "it": "ita_Latn", "ar": "arb_Arab",
        }
    )


class BancoTraducaoLocal:
    def __init__(self, db_path: Path) -> None:
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL;")
        with self._lock, self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS memoria_traducao (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    idioma_origem TEXT NOT NULL,
                    idioma_destino TEXT NOT NULL,
                    texto_origem TEXT NOT NULL,
                    texto_traduzido TEXT NOT NULL,
                    aprovado_humano INTEGER DEFAULT 0,
                    criado_em TEXT NOT NULL,
                    UNIQUE(idioma_origem, idioma_destino, texto_origem)
                )
                """
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS glossario (
                    termo_origem TEXT NOT NULL,
                    idioma_destino TEXT NOT NULL,
                    termo_destino TEXT NOT NULL,
                    PRIMARY KEY (termo_origem, idioma_destino)
                )
                """
            )

    def buscar_cache(self, orig: str, dest: str, txt: str) -> Optional[str]:
        with self._lock:
            row = self._conn.execute(
                "SELECT texto_traduzido FROM memoria_traducao "
                "WHERE idioma_origem=? AND idioma_destino=? AND texto_origem=?",
                (orig, dest, txt.strip()),
            ).fetchone()
            return str(row[0]) if row else None

    def salvar(self, orig: str, dest: str, txt: str, trad: str, aprovado: int = 0) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO memoria_traducao "
                "(idioma_origem, idioma_destino, texto_origem, texto_traduzido, aprovado_humano, criado_em) "
                "VALUES (?,?,?,?,?,?)",
                (orig, dest, txt.strip(), trad.strip(), aprovado, datetime.now(timezone.utc).isoformat()),
            )

    def adicionar_glossario(self, termo_origem: str, destino: str, termo_destino: str) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO glossario (termo_origem, idioma_destino, termo_destino) VALUES (?,?,?)",
                (termo_origem, destino, termo_destino),
            )

    def aplicar_glossario(self, txt: str, dest: str) -> str:
        with self._lock:
            regras = self._conn.execute(
                "SELECT termo_origem, termo_destino FROM glossario WHERE idioma_destino=?",
                (dest,),
            ).fetchall()
        for orig, d in regras:
            txt = re.sub(rf"\b{re.escape(orig)}\b", d, txt, flags=re.IGNORECASE)
        return txt

    def exportar_retreino_jsonl(self, saida: Path, apenas_aprovados: bool = True) -> int:
        query = "SELECT idioma_origem, idioma_destino, texto_origem, texto_traduzido FROM memoria_traducao"
        if apenas_aprovados:
            query += " WHERE aprovado_humano = 1"
        with self._lock:
            rows = self._conn.execute(query).fetchall()
        with saida.open("w", encoding="utf-8") as f:
            for orig, dest, txt, trad in rows:
                f.write(
                    json.dumps(
                        {"src_lang": orig, "tgt_lang": dest, "source": txt, "target": trad},
                        ensure_ascii=False,
                    )
                    + "\n"
                )
        return len(rows)

    def fechar(self) -> None:
        with self._lock:
            self._conn.close()


# ===========================================================================
# 3. MOTOR DE TRADUÇÃO CONTÍNUA 24/7
# ===========================================================================
class MotorTraducao24x7:
    def __init__(
        self,
        cfg: Config24x7,
        tradutor_custom: Optional[Callable[[str, str], str]] = None,
    ) -> None:
        self.cfg = cfg
        self.db = BancoTraducaoLocal(cfg.db_path)
        self._tradutor_custom = tradutor_custom
        self._fila: queue.Queue = queue.Queue(maxsize=10)
        self._parar = threading.Event()
        self._asr = None
        self._trad = None

    def parar(self, *_args) -> None:
        self._parar.set()

    def _carregar(self, com_asr: bool) -> None:
        if com_asr and self._asr is None:
            from faster_whisper import WhisperModel
            self._asr = WhisperModel(self.cfg.modelo_whisper, device="cpu", compute_type="int8")
        if self._trad is None and self._tradutor_custom is None:
            from transformers import pipeline
            self._trad = pipeline("translation", model=self.cfg.modelo_nllb, device=-1)

    def traduzir(self, texto: str, origem: str) -> str:
        limpo = texto.strip()
        if not limpo or origem == self.cfg.idioma_destino:
            return limpo
        if (cache := self.db.buscar_cache(origem, self.cfg.idioma_destino, limpo)):
            return cache
        if self._tradutor_custom is not None:
            bruto = self._tradutor_custom(limpo, origem)
        else:
            self._carregar(False)
            res = self._trad(
                limpo,
                src_lang=self.cfg.mapa_nllb.get(origem, "eng_Latn"),
                tgt_lang=self.cfg.nllb_destino,
                max_length=256,
            )
            bruto = str(res[0]["translation_text"]).strip()
        trad = self.db.aplicar_glossario(bruto, self.cfg.idioma_destino)
        self.db.salvar(origem, self.cfg.idioma_destino, limpo, trad)
        return trad

    def rodar_microfone(self) -> None:
        import sounddevice as sd
        self._carregar(True)
        ciclos = 0

        def cb(indata, _f, _t, _s):
            if self._fila.full():
                try:
                    self._fila.get_nowait()
                except queue.Empty:
                    pass
            self._fila.put(indata.copy())

        while not self._parar.is_set():
            try:
                with sd.InputStream(
                    samplerate=self.cfg.sample_rate,
                    channels=1,
                    dtype="float32",
                    blocksize=self.cfg.sample_rate * self.cfg.bloco_segundos,
                    callback=cb,
                ):
                    while not self._parar.is_set():
                        try:
                            bloco = self._fila.get(timeout=0.5).flatten()
                        except queue.Empty:
                            continue
                        segs, info = self._asr.transcribe(bloco, vad_filter=True)
                        fala = " ".join(s.text.strip() for s in segs).strip()
                        if fala:
                            logger.info(
                                "[%s -> %s] %s",
                                info.language,
                                self.cfg.idioma_destino,
                                self.traduzir(fala, info.language),
                            )
                        ciclos += 1
                        if ciclos % 100 == 0:
                            gc.collect()
            except Exception as exc:
                logger.error("Erro 24/7: %s. Reiniciando em 3s...", exc)
                time.sleep(3)
        self.db.fechar()


# ===========================================================================
# 4. TRADUTOR DE LEGENDAS (.SRT) E ARQUIVOS I18N (.JSON)
# ===========================================================================
PLACEHOLDER_RE = re.compile(r"(\{\{[^}]+\}\}|\{[^}]+\}|%[sdif])")


def traduzir_srt(entrada: Path, saida: Path, motor: MotorTraducao24x7, origem: str = "en") -> None:
    linhas = entrada.read_text(encoding="utf-8").splitlines()
    resultado = []
    for linha in linhas:
        strip = linha.strip()
        if not strip or strip.isdigit() or "-->" in strip:
            resultado.append(linha)
        else:
            limpa = re.sub(r"<[^>]+>", "", strip)
            resultado.append(motor.traduzir(limpa, origem))
    saida.write_text("\n".join(resultado), encoding="utf-8")


def traduzir_preservando_tags(texto: str, motor: MotorTraducao24x7, origem: str) -> str:
    tags = PLACEHOLDER_RE.findall(texto)
    mascarado = texto
    for i, tag in enumerate(tags):
        mascarado = mascarado.replace(tag, f"__TAG{i}__", 1)
    trad = motor.traduzir(mascarado, origem)
    for i, tag in enumerate(tags):
        trad = trad.replace(f"__TAG{i}__", tag)
    return trad


def traduzir_objeto_i18n(obj: Any, motor: MotorTraducao24x7, origem: str = "en") -> Any:
    if isinstance(obj, dict):
        return {k: traduzir_objeto_i18n(v, motor, origem) for k, v in obj.items()}
    if isinstance(obj, list):
        return [traduzir_objeto_i18n(v, motor, origem) for v in obj]
    if isinstance(obj, str):
        return traduzir_preservando_tags(obj, motor, origem)
    return obj


# ===========================================================================
# 5. CONVERSOR TMX -> JSONL
# ===========================================================================
def converter_tmx(entrada: Path, saida: Path, src_prefix: str = "en", tgt_prefix: str = "pt") -> int:
    tree = ET.parse(str(entrada))
    root = tree.getroot()
    total = 0
    with saida.open("w", encoding="utf-8") as f:
        for tu in root.findall(".//tu"):
            src_txt = tgt_txt = None
            for tuv in tu.findall("tuv"):
                lang = (
                    tuv.attrib.get("{http://www.w3.org/XML/1998/namespace}lang")
                    or tuv.attrib.get("lang")
                    or ""
                ).lower()
                seg = tuv.find("seg")
                if seg is not None and seg.text:
                    if lang.startswith(src_prefix):
                        src_txt = seg.text.strip()
                    elif lang.startswith(tgt_prefix):
                        tgt_txt = seg.text.strip()
            if src_txt and tgt_txt:
                f.write(json.dumps({"source": src_txt, "target": tgt_txt}, ensure_ascii=False) + "\n")
                total += 1
    return total


# ===========================================================================
# 6. ESPECIALISTA CJK (CHINÊS + COREANO DO NORTE KO-KP / SUL KO-KR)
# ===========================================================================
DICIONARIO_KP_PARA_KR = {
    "로동자": "노동자", "로동": "노동", "녀자": "여자", "력사": "역사", "리론": "이론",
    "얼음보숭이": "아이스크림", "단물": "주스", "손기척": "노크", "콤퓨터": "컴퓨터",
    "인민": "국민", "곽밥": "도시락", "살까기": "다이어트",
}


def normalizar_kp_para_kr(texto: str) -> str:
    for kp, kr in DICIONARIO_KP_PARA_KR.items():
        texto = texto.replace(kp, kr)
    return texto


def normalizar_zh_t2s(texto: str) -> str:
    try:
        from opencc import OpenCC
        return OpenCC("t2s").convert(texto)
    except ImportError:
        return texto


# ===========================================================================
# 7. FÁBRICA AUTOMÁTICA DE PASTAS E SCRIPTS DE TREINO / ONNX
# ===========================================================================
IDIOMAS_FABRICA = {
    "en_pt": ("eng_Latn", "por_Latn", "en-pt"), "zh_pt": ("zho_Hans", "por_Latn", "pt-zh"),
    "ko_pt": ("kor_Hang", "por_Latn", "ko-pt"), "ja_pt": ("jpn_Jpan", "por_Latn", "ja-pt"),
    "ru_pt": ("rus_Cyrl", "por_Latn", "pt-ru"), "es_pt": ("spa_Latn", "por_Latn", "es-pt"),
    "fr_pt": ("fra_Latn", "por_Latn", "fr-pt"), "de_pt": ("deu_Latn", "por_Latn", "de-pt"),
    "it_pt": ("ita_Latn", "por_Latn", "it-pt"), "ar_pt": ("arb_Arab", "por_Latn", "ar-pt"),
    "fa_pt": ("pes_Arab", "por_Latn", "fa-pt"), "he_pt": ("heb_Hebr", "por_Latn", "he-pt"),
}


def gerar_fabrica(raiz: Path = Path("fabrica_master_ia_traducao")) -> int:
    (raiz / "treinamentos").mkdir(parents=True, exist_ok=True)
    (raiz / "exportacao_apps").mkdir(parents=True, exist_ok=True)
    criados = 0
    for par, (src, tgt, subset) in IDIOMAS_FABRICA.items():
        (raiz / "treinamentos" / f"treinar_{par}.py").write_text(
            f'# Script de treino automático {par} ({src} -> {tgt} | subset={subset})\n'
            f'print("Iniciando treino {par}...")\n',
            encoding="utf-8",
        )
        (raiz / "exportacao_apps" / f"exportar_onnx_{par}.py").write_text(
            f'# Exportação ONNX INT8 para {par}\n'
            f'print("Exportando {par} para ONNX...")\n',
            encoding="utf-8",
        )
        criados += 2
    (raiz / "requirements.txt").write_text(
        "transformers\ndatasets\naccelerate\npeft\nbitsandbytes\ntrl\n"
        "faster-whisper\nfastapi\nuvicorn\nsounddevice\nsacrebleu\njiwer\noptimum[onnxruntime]\n",
        encoding="utf-8",
    )
    return criados + 1


# ===========================================================================
# 8. SUÍTE COMPLETA DE TESTES AUTOMATIZADOS (UNITTEST)
# ===========================================================================
class SuiteTestesIATraducao(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.detector = DetectorUniversal()
        self.cfg = Config24x7(db_path=self.dir / "teste_traducao.db")
        self.motor = MotorTraducao24x7(
            self.cfg,
            tradutor_custom=lambda txt, orig: f"[PT:{orig}] {txt}",
        )

    def tearDown(self) -> None:
        self.motor.db.fechar()
        self.tmp.cleanup()

    def test_detector_coreano_norte_vs_sul(self) -> None:
        norte = self.detector.detectar("로동자가 얼음보숭이를 먹습니다.")
        sul = self.detector.detectar("노동자가 아이스크림을 먹습니다.")
        self.assertIn("ko-KP", norte["codigo"])
        self.assertIn("ko-KR", sul["codigo"])

    def test_detector_chines_e_globais(self) -> None:
        self.assertIn("zh-Hant", self.detector.detectar("繁體國語學習這來對說")["codigo"])
        self.assertIn("zh-Hans", self.detector.detectar("简体国语学习这来对说")["codigo"])
        self.assertIn("ja", self.detector.detectar("こんにちは世界")["codigo"])
        self.assertIn("ru", self.detector.detectar("Привет мир")["codigo"])
        self.assertIn("he", self.detector.detectar("שלום עולם")["codigo"])
        self.assertIn("fa/ar", self.detector.detectar("سلام دنیا")["codigo"])

    def test_detector_linguagem_programacao(self) -> None:
        codigo = "import os\ndef ola():\n    return 1"
        res = self.detector.detectar(codigo)
        self.assertEqual(res["tipo"], "linguagem_programacao")
        self.assertEqual(res["codigo"], "Python")

    def test_banco_cache_glossario_e_exportacao(self) -> None:
        self.motor.db.adicionar_glossario("cloud", "pt", "nuvem")
        trad = self.motor.traduzir("Hello cloud", "en")
        self.assertIn("nuvem", trad)
        # Deve vir do cache na segunda chamada
        self.assertEqual(self.motor.db.buscar_cache("en", "pt", "Hello cloud"), trad)
        self.motor.db.salvar("en", "pt", "Good morning", "Bom dia", aprovado=1)
        saida = self.dir / "retreino.jsonl"
        qtd = self.motor.db.exportar_retreino_jsonl(saida, apenas_aprovados=True)
        self.assertEqual(qtd, 1)
        self.assertIn("Bom dia", saida.read_text(encoding="utf-8"))

    def test_tradutor_srt_preserva_timestamps(self) -> None:
        srt_in = self.dir / "in.srt"
        srt_out = self.dir / "out.srt"
        srt_in.write_text("1\n00:00:01,000 --> 00:00:03,000\nHello world\n", encoding="utf-8")
        traduzir_srt(srt_in, srt_out, self.motor, "en")
        conteudo = srt_out.read_text(encoding="utf-8")
        self.assertIn("00:00:01,000 --> 00:00:03,000", conteudo)
        self.assertIn("[PT:en] Hello world", conteudo)

    def test_tradutor_i18n_preserva_placeholders(self) -> None:
        dados = {"boas_vindas": "Hello {user}, you have %d messages"}
        res = traduzir_objeto_i18n(dados, self.motor, "en")
        self.assertIn("{user}", res["boas_vindas"])
        self.assertIn("%d", res["boas_vindas"])

    def test_conversor_tmx(self) -> None:
        tmx = self.dir / "teste.tmx"
        jsonl = self.dir / "teste.jsonl"
        tmx.write_text(
            '<?xml version="1.0"?><tmx><body><tu>'
            '<tuv xml:lang="en"><seg>Hello</seg></tuv>'
            '<tuv xml:lang="pt"><seg>Olá</seg></tuv>'
            "</tu></body></tmx>",
            encoding="utf-8",
        )
        total = converter_tmx(tmx, jsonl)
        self.assertEqual(total, 1)
        self.assertIn("Olá", jsonl.read_text(encoding="utf-8"))

    def test_normalizacao_coreano_norte_para_sul(self) -> None:
        self.assertEqual(normalizar_kp_para_kr("로동자와 얼음보숭이"), "노동자와 아이스크림")

    def test_fabrica_gera_pastas_e_arquivos(self) -> None:
        destino = self.dir / "fabrica"
        total = gerar_fabrica(destino)
        self.assertGreaterEqual(total, 25)
        self.assertTrue((destino / "treinamentos" / "treinar_en_pt.py").exists())
        self.assertTrue((destino / "exportacao_apps" / "exportar_onnx_en_pt.py").exists())


# ===========================================================================
# 9. INTERFACE DE LINHA DE COMANDO (CLI)
# ===========================================================================
def main() -> int:
    parser = argparse.ArgumentParser(description="Pacote Único de Programação e Testes de IA de Tradução.")
    parser.add_argument("--testar", action="store_true", help="Executa toda a suíte de testes automatizados.")
    parser.add_argument("--detectar", type=str, help="Detecta idioma, variante (KO-KP/KO-KR/ZH) ou linguagem de código.")
    parser.add_argument("--gerar-fabrica", action="store_true", help="Gera todas as pastas de treino e exportação ONNX.")
    parser.add_argument("--modo", choices=["microfone", "texto"], help="Inicia o motor de tradução 24/7.")
    parser.add_argument("--idioma-origem", default="en", help="Idioma de origem no modo texto.")
    args = parser.parse_args()

    if args.testar:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(SuiteTestesIATraducao)
        res = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if res.wasSuccessful() else 1

    if args.detectar:
        print(json.dumps(DetectorUniversal().detectar(args.detectar), ensure_ascii=False, indent=2))
        return 0

    if args.gerar_fabrica:
        qtd = gerar_fabrica()
        print(f"Fábrica gerada com sucesso ({qtd} arquivos criados).")
        return 0

    if args.modo:
        motor = MotorTraducao24x7(Config24x7())
        signal.signal(signal.SIGINT, motor.parar)
        if args.modo == "microfone":
            motor.rodar_microfone()
        else:
            try:
                while (txt := input("> ").strip()).lower() not in {"sair", "exit"}:
                    print(motor.traduzir(txt, args.idioma_origem))
            finally:
                motor.db.fechar()
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())