# Compêndio Completo — Suíte Open-Source de IAs de Tradução, Voz, Navegador & Treinamento (v4.0)

Este documento reúne a estrutura completa extraída e todos os **41 arquivos-fonte integrais** (cobrindo **46 projetos open-source catalogados**).

## Estrutura Completa de Pastas
```text
open_source_translation_ais/
├── 01_nllb_200_meta/
│   └── nllb_translator.py
├── 02_argos_offline/
│   └── argos_offline_translator.py
├── 03_opus_mt_marian/
│   └── opus_mt_translator.py
├── 04_ctranslate2_fast/
│   └── ct2_fast_engine.py
├── 05_seamless_m4t_multimodal/
│   └── seamless_multimodal.py
├── 06_local_llm_translator/
│   └── ollama_ltengine_client.py
├── 07_subtitle_srt_vtt_translator/
│   └── subtitle_ai_translator.py
├── 08_browser_web_translator/
│   ├── index.html
│   └── translator_app.js
├── 09_unified_fastapi_server/
│   └── api_server.py
├── 10_madlad400_and_m2m100/
│   └── madlad_m2m_translator.py
├── 11_training_nllb_marian_finetune/
│   └── train_seq2seq_mt.py
├── 12_training_llm_lora_qlora/
│   └── train_llm_translation_lora.py
├── 13_dataset_cleaner_and_builder/
│   └── prepare_parallel_corpus.py
├── 14_evaluation_bleu_chrf_comet/
│   └── evaluate_translations.py
├── 15_training_configs_opennmt_marian/
│   ├── llama_factory_hunyuan_mt.yaml
│   ├── marian_train_config.yml
│   ├── opennmt_transformer.yaml
│   ├── opusfilter_config.yaml
│   └── sample_parallel_en_pt.jsonl
├── 16_github_cloner_script/
│   ├── clone_all_repos.ps1
│   └── clone_all_repos.sh
├── 17_tests/
│   └── test_suite_validation.py
├── 18_hunyuan_mt_and_glossary/
│   └── hunyuan_mt_translator.py
├── 19_browser_extension_mv3/
│   ├── background.js
│   ├── content_script.js
│   ├── manifest.json
│   ├── popup.html
│   └── popup.js
├── 20_document_markdown_html_epub_translator/
│   └── doc_structure_translator.py
├── 21_agentic_multi_pass_translator/
│   └── agentic_translation_pipeline.py
├── 22_tokenizer_and_export_pipeline/
│   └── train_spm_and_export.py
├── 23_translategemma_and_seedx/
│   └── translategemma_seedx_translator.py
├── 24_realtime_audio_whisper_simul/
│   └── realtime_speech_translator.py
├── 25_adaptive_tm_and_pdf_ocr/
│   └── adaptive_tm_pdf_ocr.py
├── catalog/
│   ├── ai_translation_training_catalog.json
│   ├── catalog_explorer.py
│   └── dashboard.html
├── COMPENDIO_COMPLETO_V4.md
├── README.md
├── docker-compose.yml
└── requirements.txt
```

## Índice de Arquivos
- `01_nllb_200_meta/nllb_translator.py` (5442 bytes)
- `02_argos_offline/argos_offline_translator.py` (2794 bytes)
- `03_opus_mt_marian/opus_mt_translator.py` (2421 bytes)
- `04_ctranslate2_fast/ct2_fast_engine.py` (2654 bytes)
- `05_seamless_m4t_multimodal/seamless_multimodal.py` (3188 bytes)
- `06_local_llm_translator/ollama_ltengine_client.py` (4722 bytes)
- `07_subtitle_srt_vtt_translator/subtitle_ai_translator.py` (4959 bytes)
- `08_browser_web_translator/index.html` (3605 bytes)
- `08_browser_web_translator/translator_app.js` (2985 bytes)
- `09_unified_fastapi_server/api_server.py` (6888 bytes)
- `10_madlad400_and_m2m100/madlad_m2m_translator.py` (3204 bytes)
- `11_training_nllb_marian_finetune/train_seq2seq_mt.py` (4490 bytes)
- `12_training_llm_lora_qlora/train_llm_translation_lora.py` (4712 bytes)
- `13_dataset_cleaner_and_builder/prepare_parallel_corpus.py` (5543 bytes)
- `14_evaluation_bleu_chrf_comet/evaluate_translations.py` (3728 bytes)
- `15_training_configs_opennmt_marian/llama_factory_hunyuan_mt.yaml` (645 bytes)
- `15_training_configs_opennmt_marian/marian_train_config.yml` (840 bytes)
- `15_training_configs_opennmt_marian/opennmt_transformer.yaml` (1183 bytes)
- `15_training_configs_opennmt_marian/opusfilter_config.yaml` (1194 bytes)
- `15_training_configs_opennmt_marian/sample_parallel_en_pt.jsonl` (2561 bytes)
- `16_github_cloner_script/clone_all_repos.ps1` (2754 bytes)
- `16_github_cloner_script/clone_all_repos.sh` (2644 bytes)
- `17_tests/test_suite_validation.py` (7518 bytes)
- `18_hunyuan_mt_and_glossary/hunyuan_mt_translator.py` (4572 bytes)
- `19_browser_extension_mv3/background.js` (1425 bytes)
- `19_browser_extension_mv3/content_script.js` (3732 bytes)
- `19_browser_extension_mv3/manifest.json` (793 bytes)
- `19_browser_extension_mv3/popup.html` (2011 bytes)
- `19_browser_extension_mv3/popup.js` (1463 bytes)
- `20_document_markdown_html_epub_translator/doc_structure_translator.py` (6860 bytes)
- `21_agentic_multi_pass_translator/agentic_translation_pipeline.py` (4456 bytes)
- `22_tokenizer_and_export_pipeline/train_spm_and_export.py` (3334 bytes)
- `23_translategemma_and_seedx/translategemma_seedx_translator.py` (6790 bytes)
- `24_realtime_audio_whisper_simul/realtime_speech_translator.py` (5055 bytes)
- `25_adaptive_tm_and_pdf_ocr/adaptive_tm_pdf_ocr.py` (5915 bytes)
- `README.md` (5289 bytes)
- `catalog/ai_translation_training_catalog.json` (24907 bytes)
- `catalog/catalog_explorer.py` (4405 bytes)
- `catalog/dashboard.html` (26498 bytes)
- `docker-compose.yml` (497 bytes)
- `requirements.txt` (1029 bytes)

## `01_nllb_200_meta/nllb_translator.py`
```python
"""
Tradutor Open-Source completo usando Meta NLLB-200 (No Language Left Behind).
Suporta 200 idiomas (por_Latn, eng_Latn, spa_Latn, jpn_Jpan, zho_Hans, etc.).
"""

import argparse
import re
from pathlib import Path
from typing import List
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

LANG_CODES = {
    "pt": "por_Latn",
    "en": "eng_Latn",
    "es": "spa_Latn",
    "fr": "fra_Latn",
    "de": "deu_Latn",
    "it": "ita_Latn",
    "ja": "jpn_Jpan",
    "ko": "kor_Hang",
    "zh": "zho_Hans",
    "zh-tw": "zho_Hant",
    "ru": "rus_Cyrl",
    "ar": "arb_Arab",
    "hi": "hin_Deva",
    "tr": "tur_Latn",
    "nl": "nld_Latn",
    "pl": "pol_Latn",
}


class NLLB200Translator:
    def __init__(
        self,
        model_name: str = "facebook/nllb-200-distilled-600M",
        device: str | None = None,
        use_fp16: bool = True,
    ):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.dtype = torch.float16 if (use_fp16 and self.device == "cuda") else torch.float32
        print(f"[NLLB-200] Carregando {model_name} em {self.device} ({self.dtype})...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            model_name, torch_dtype=self.dtype
        ).to(self.device)
        self.model.eval()

    @staticmethod
    def resolve_lang(code: str) -> str:
        return LANG_CODES.get(code.lower(), code)

    @staticmethod
    def split_chunks(text: str, max_chars: int = 900) -> List[str]:
        paragraphs = text.split("\n")
        chunks: List[str] = []
        for para in paragraphs:
            if not para.strip():
                chunks.append("")
                continue
            if len(para) <= max_chars:
                chunks.append(para)
                continue
            sentences = re.split(r"(?<=[.!?])\s+", para)
            buf = ""
            for sent in sentences:
                if len(buf) + len(sent) + 1 <= max_chars:
                    buf = f"{buf} {sent}".strip()
                else:
                    if buf:
                        chunks.append(buf)
                    buf = sent
            if buf:
                chunks.append(buf)
        return chunks

    @torch.inference_mode()
    def translate_batch(
        self,
        texts: List[str],
        src_lang: str = "en",
        tgt_lang: str = "pt",
        max_new_tokens: int = 512,
        num_beams: int = 4,
    ) -> List[str]:
        src_code = self.resolve_lang(src_lang)
        tgt_code = self.resolve_lang(tgt_lang)
        self.tokenizer.src_lang = src_code
        forced_bos_id = self.tokenizer.convert_tokens_to_ids(tgt_code)

        non_empty_indices = [i for i, t in enumerate(texts) if t.strip()]
        non_empty_texts = [texts[i] for i in non_empty_indices]
        if not non_empty_texts:
            return ["" for _ in texts]

        encoded = self.tokenizer(
            non_empty_texts,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=1024,
        ).to(self.device)

        generated = self.model.generate(
            **encoded,
            forced_bos_token_id=forced_bos_id,
            max_new_tokens=max_new_tokens,
            num_beams=num_beams,
            early_stopping=True,
        )
        decoded = self.tokenizer.batch_decode(generated, skip_special_tokens=True)

        out = ["" for _ in texts]
        for idx, translation in zip(non_empty_indices, decoded):
            out[idx] = translation
        return out

    def translate_text(
        self, text: str, src_lang: str = "en", tgt_lang: str = "pt", batch_size: int = 8
    ) -> str:
        chunks = self.split_chunks(text)
        translated_chunks: List[str] = []
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            translated_chunks.extend(self.translate_batch(batch, src_lang, tgt_lang))
        return "\n".join(translated_chunks)

    def translate_file(self, input_path: str, output_path: str, src_lang: str, tgt_lang: str) -> None:
        raw = Path(input_path).read_text(encoding="utf-8")
        translated = self.translate_text(raw, src_lang=src_lang, tgt_lang=tgt_lang)
        Path(output_path).write_text(translated, encoding="utf-8")
        print(f"[NLLB-200] Arquivo salvo em: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Tradutor Meta NLLB-200 Open Source")
    parser.add_argument("--text", type=str)
    parser.add_argument("--input-file", type=str)
    parser.add_argument("--output-file", type=str)
    parser.add_argument("--src", type=str, default="en")
    parser.add_argument("--tgt", type=str, default="pt")
    parser.add_argument("--model", type=str, default="facebook/nllb-200-distilled-600M")
    args = parser.parse_args()

    translator = NLLB200Translator(model_name=args.model)
    if args.input_file and args.output_file:
        translator.translate_file(args.input_file, args.output_file, args.src, args.tgt)
    elif args.text:
        print(translator.translate_text(args.text, args.src, args.tgt))
    else:
        sample = "Open-source neural machine translation empowers developers worldwide."
        print("Original:", sample)
        print("Tradução:", translator.translate_text(sample, "en", "pt"))


if __name__ == "__main__":
    main()
```

## `02_argos_offline/argos_offline_translator.py`
```python
"""
Tradutor 100% Offline usando Argos Translate (CTranslate2 + OpenNMT local).
"""

import argparse
from pathlib import Path
import argostranslate.package
import argostranslate.translate


def ensure_language_package(from_code: str, to_code: str) -> None:
    installed_languages = argostranslate.translate.get_installed_languages()
    src = next((l for l in installed_languages if l.code == from_code), None)
    tgt = next((l for l in installed_languages if l.code == to_code), None)
    if src and tgt and src.get_translation(tgt):
        return

    print(f"[Argos] Atualizando índice de pacotes para {from_code} -> {to_code}...")
    argostranslate.package.update_package_index()
    available = argostranslate.package.get_available_packages()

    pkg = next(
        (p for p in available if p.from_code == from_code and p.to_code == to_code),
        None,
    )
    if pkg is None:
        if from_code != "en" and to_code != "en":
            ensure_language_package(from_code, "en")
            ensure_language_package("en", to_code)
            return
        raise ValueError(f"Pacote Argos não encontrado para {from_code} -> {to_code}")

    download_path = pkg.download()
    argostranslate.package.install_from_path(download_path)


def translate_offline(text: str, from_code: str = "en", to_code: str = "pt") -> str:
    ensure_language_package(from_code, to_code)
    return argostranslate.translate.translate(text, from_code, to_code)


def translate_directory(input_dir: str, output_dir: str, from_code: str, to_code: str) -> None:
    ensure_language_package(from_code, to_code)
    in_path = Path(input_dir)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    for file in in_path.glob("*.txt"):
        content = file.read_text(encoding="utf-8")
        translated = argostranslate.translate.translate(content, from_code, to_code)
        dest = out_path / f"{file.stem}_{to_code}{file.suffix}"
        dest.write_text(translated, encoding="utf-8")
        print(f"[Argos] Traduzido: {file.name} -> {dest.name}")


def main():
    parser = argparse.ArgumentParser(description="Argos Translate 100% Offline")
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--text", type=str)
    parser.add_argument("--input-dir", type=str)
    parser.add_argument("--output-dir", type=str, default="./traduzidos_argos")
    args = parser.parse_args()

    if args.input_dir:
        translate_directory(args.input_dir, args.output_dir, args.src, args.tgt)
    else:
        sample = args.text or "Privacy-first offline AI translation running directly on your CPU."
        print("Resultado:", translate_offline(sample, args.src, args.tgt))


if __name__ == "__main__":
    main()
```

## `03_opus_mt_marian/opus_mt_translator.py`
```python
"""
Tradutor rápido baseado em Helsinki-NLP OPUS-MT / MarianNMT (~300MB por modelo).
"""

import argparse
from typing import List
import torch
from transformers import MarianMTModel, MarianTokenizer


class OpusMTTranslator:
    MODEL_MAP = {
        ("en", "pt"): "Helsinki-NLP/opus-mt-tc-big-en-pt",
        ("pt", "en"): "Helsinki-NLP/opus-mt-ROMANCE-en",
        ("en", "es"): "Helsinki-NLP/opus-mt-en-es",
        ("es", "en"): "Helsinki-NLP/opus-mt-es-en",
        ("en", "fr"): "Helsinki-NLP/opus-mt-en-fr",
        ("fr", "en"): "Helsinki-NLP/opus-mt-fr-en",
        ("ja", "en"): "Helsinki-NLP/opus-mt-ja-en",
        ("de", "en"): "Helsinki-NLP/opus-mt-de-en",
    }

    def __init__(self, src_lang: str = "en", tgt_lang: str = "pt", custom_model: str | None = None):
        self.src_lang = src_lang
        self.tgt_lang = tgt_lang
        self.model_name = custom_model or self.MODEL_MAP.get(
            (src_lang, tgt_lang), f"Helsinki-NLP/opus-mt-{src_lang}-{tgt_lang}"
        )
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = MarianTokenizer.from_pretrained(self.model_name)
        self.model = MarianMTModel.from_pretrained(self.model_name).to(self.device)
        self.model.eval()

    @torch.inference_mode()
    def translate(self, texts: List[str], num_beams: int = 4) -> List[str]:
        prepared = [f">>por<< {t}" for t in texts] if ("tc-big-en-pt" in self.model_name and self.tgt_lang == "pt") else texts
        batch = self.tokenizer(prepared, return_tensors="pt", padding=True, truncation=True, max_length=512).to(self.device)
        outputs = self.model.generate(**batch, num_beams=num_beams, max_new_tokens=512, early_stopping=True)
        return self.tokenizer.batch_decode(outputs, skip_special_tokens=True)


def main():
    parser = argparse.ArgumentParser(description="Tradutor Helsinki-NLP OPUS-MT (MarianNMT)")
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--model", default=None)
    parser.add_argument("--text", nargs="+", default=["Machine translation with MarianNMT is extremely fast on CPU and GPU."])
    args = parser.parse_args()

    engine = OpusMTTranslator(args.src, args.tgt, args.model)
    for orig, trans in zip(args.text, engine.translate(args.text)):
        print(f"IN : {orig}\nOUT: {trans}\n")


if __name__ == "__main__":
    main()
```

## `04_ctranslate2_fast/ct2_fast_engine.py`
```python
"""
Inferência Ultrarrápida com OpenNMT CTranslate2 (C++ / INT8 / AVX2 / CUDA).
"""

import argparse
import subprocess
from pathlib import Path
from typing import List
import ctranslate2
import transformers


def convert_hf_model_to_ct2(
    hf_model: str = "facebook/nllb-200-distilled-600M",
    output_dir: str = "./ct2_nllb_int8",
    quantization: str = "int8",
) -> Path:
    out_path = Path(output_dir)
    if (out_path / "model.bin").exists():
        return out_path
    cmd = [
        "ct2-transformers-converter",
        "--model", hf_model,
        "--output_dir", str(out_path),
        "--quantization", quantization,
        "--force",
    ]
    subprocess.run(cmd, check=True)
    return out_path


class FastCT2Translator:
    def __init__(
        self,
        ct2_model_dir: str,
        tokenizer_name: str = "facebook/nllb-200-distilled-600M",
        device: str = "auto",
        compute_type: str = "int8",
    ):
        self.translator = ctranslate2.Translator(
            ct2_model_dir, device=device, compute_type=compute_type, inter_threads=4, intra_threads=4
        )
        self.tokenizer = transformers.AutoTokenizer.from_pretrained(tokenizer_name)

    def translate(
        self,
        texts: List[str],
        src_lang: str = "eng_Latn",
        tgt_lang: str = "por_Latn",
        beam_size: int = 4,
    ) -> List[str]:
        self.tokenizer.src_lang = src_lang
        source_tokens = [self.tokenizer.convert_ids_to_tokens(self.tokenizer.encode(t)) for t in texts]
        results = self.translator.translate_batch(
            source_tokens, target_prefix=[[tgt_lang]] * len(texts), beam_size=beam_size, max_decoding_length=512
        )
        return [
            self.tokenizer.decode(self.tokenizer.convert_tokens_to_ids(res.hypotheses[0][1:]))
            for res in results
        ]


def main():
    parser = argparse.ArgumentParser(description="Motor Rápido CTranslate2 para NLLB-200")
    parser.add_argument("--convert", action="store_true")
    parser.add_argument("--hf-model", default="facebook/nllb-200-distilled-600M")
    parser.add_argument("--ct2-dir", default="./ct2_nllb_int8")
    parser.add_argument("--src", default="eng_Latn")
    parser.add_argument("--tgt", default="por_Latn")
    parser.add_argument("--text", default="CTranslate2 accelerates Transformer inference massively.")
    args = parser.parse_args()

    if args.convert:
        convert_hf_model_to_ct2(args.hf_model, args.ct2_dir)
    engine = FastCT2Translator(args.ct2_dir, args.hf_model)
    print("Tradução:", engine.translate([args.text], args.src, args.tgt)[0])


if __name__ == "__main__":
    main()
```

## `05_seamless_m4t_multimodal/seamless_multimodal.py`
```python
"""
Tradutor Multimodal Open-Source: Meta SeamlessM4T v2 (T2TT, S2TT, T2ST).
"""

import argparse
import scipy.io.wavfile as wavfile
import torch
import torchaudio
from transformers import AutoProcessor, SeamlessM4Tv2Model


class SeamlessM4TTranslator:
    def __init__(self, model_id: str = "facebook/seamless-m4t-v2-large"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.processor = AutoProcessor.from_pretrained(model_id)
        self.model = SeamlessM4Tv2Model.from_pretrained(model_id).to(self.device)
        self.sample_rate = self.model.config.sampling_rate

    @torch.inference_mode()
    def text_to_text(self, text: str, src_lang: str = "eng", tgt_lang: str = "por") -> str:
        inputs = self.processor(text=text, src_lang=src_lang, return_tensors="pt").to(self.device)
        tokens = self.model.generate(**inputs, tgt_lang=tgt_lang, generate_speech=False)
        return self.processor.decode(tokens[0].tolist()[0], skip_special_tokens=True)

    @torch.inference_mode()
    def speech_to_text(self, audio_path: str, tgt_lang: str = "por") -> str:
        waveform, sr = torchaudio.load(audio_path)
        if sr != 16000:
            waveform = torchaudio.functional.resample(waveform, orig_freq=sr, new_freq=16000)
        if waveform.shape[0] > 1:
            waveform = waveform.mean(dim=0, keepdim=True)
        inputs = self.processor(audios=waveform.squeeze(0), sampling_rate=16000, return_tensors="pt").to(self.device)
        tokens = self.model.generate(**inputs, tgt_lang=tgt_lang, generate_speech=False)
        return self.processor.decode(tokens[0].tolist()[0], skip_special_tokens=True)

    @torch.inference_mode()
    def text_to_speech_translation(
        self, text: str, src_lang: str = "eng", tgt_lang: str = "por", out_wav: str = "out_pt.wav"
    ) -> str:
        inputs = self.processor(text=text, src_lang=src_lang, return_tensors="pt").to(self.device)
        audio_array = self.model.generate(**inputs, tgt_lang=tgt_lang)[0].cpu().numpy().squeeze()
        wavfile.write(out_wav, rate=self.sample_rate, data=audio_array)
        return out_wav


def main():
    parser = argparse.ArgumentParser(description="Meta SeamlessM4T v2 Multimodal Translator")
    parser.add_argument("--mode", choices=["t2t", "s2t", "t2s"], default="t2t")
    parser.add_argument("--src", default="eng")
    parser.add_argument("--tgt", default="por")
    parser.add_argument("--text", default="Hello! This audio was translated by an open-source AI.")
    parser.add_argument("--audio", help="Caminho WAV/MP3 para modo s2t")
    parser.add_argument("--out-wav", default="translated_audio.wav")
    args = parser.parse_args()

    engine = SeamlessM4TTranslator()
    if args.mode == "t2t":
        print(engine.text_to_text(args.text, args.src, args.tgt))
    elif args.mode == "s2t":
        if not args.audio:
            raise ValueError("Informe --audio para o modo s2t")
        print(engine.speech_to_text(args.audio, args.tgt))
    elif args.mode == "t2s":
        print("Áudio traduzido salvo em:", engine.text_to_speech_translation(args.text, args.src, args.tgt, args.out_wav))


if __name__ == "__main__":
    main()
```

## `06_local_llm_translator/ollama_ltengine_client.py`
```python
"""
Cliente Tradutor para LLMs Open-Source locais:
  - Ollama (/api/generate)
  - OpenAI-compatible local servers (vLLM, llama.cpp server, LM Studio, SGLang -> /v1/chat/completions)
  - LibreTranslate / LTEngine (/translate)
"""

import argparse
import json
from typing import Dict, List, Optional
import httpx


class LocalLLMTranslator:
    def __init__(
        self,
        backend: str = "ollama",
        base_url: str = "http://localhost:11434",
        model: str = "gemma3:4b",
        api_key: str = "local-token",
        timeout: float = 120.0,
    ):
        self.backend = backend.lower()
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout = timeout

    def build_prompt(
        self,
        text: str,
        src_lang: str,
        tgt_lang: str,
        glossary: Optional[Dict[str, str]] = None,
        tone: str = "natural e fluente",
    ) -> str:
        glossary_block = ""
        if glossary:
            lines = [f"- {k} => {v}" for k, v in glossary.items()]
            glossary_block = "Glossário obrigatório (respeite exatamente):\n" + "\n".join(lines) + "\n\n"

        return (
            f"Você é um tradutor profissional especializado de {src_lang} para {tgt_lang}.\n"
            f"Estilo: {tone}.\n"
            "Regras:\n"
            "1. Retorne APENAS o texto traduzido, sem explicações nem aspas extras.\n"
            "2. Preserve intactas tags HTML, blocos de código, placeholders como {var} e marcações Markdown.\n"
            f"{glossary_block}"
            f"Texto original:\n{text}"
        )

    def translate(
        self,
        text: str,
        src_lang: str = "Inglês",
        tgt_lang: str = "Português do Brasil",
        glossary: Optional[Dict[str, str]] = None,
        tone: str = "natural e fluente",
    ) -> str:
        if self.backend == "ollama":
            prompt = self.build_prompt(text, src_lang, tgt_lang, glossary, tone)
            payload = {"model": self.model, "prompt": prompt, "stream": False, "options": {"temperature": 0.1}}
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(f"{self.base_url}/api/generate", json=payload)
                resp.raise_for_status()
                return resp.json()["response"].strip()

        if self.backend == "openai_compat":
            prompt = self.build_prompt(text, src_lang, tgt_lang, glossary, tone)
            payload = {
                "model": self.model,
                "temperature": 0.1,
                "messages": [{"role": "user", "content": prompt}],
            }
            headers = {"Authorization": f"Bearer {self.api_key}"}
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(f"{self.base_url}/v1/chat/completions", json=payload, headers=headers)
                resp.raise_for_status()
                return resp.json()["choices"][0]["message"]["content"].strip()

        if self.backend in ("libretranslate", "ltengine"):
            payload = {"q": text, "source": src_lang, "target": tgt_lang, "format": "text"}
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(f"{self.base_url}/translate", json=payload)
                resp.raise_for_status()
                return resp.json()["translatedText"]

        raise ValueError(f"Backend desconhecido: {self.backend}")

    def translate_batch(
        self,
        texts: List[str],
        src_lang: str = "Inglês",
        tgt_lang: str = "Português do Brasil",
        glossary: Optional[Dict[str, str]] = None,
    ) -> List[str]:
        return [self.translate(t, src_lang, tgt_lang, glossary=glossary) for t in texts]


def main():
    parser = argparse.ArgumentParser(description="Cliente Tradutor Ollama / vLLM / llama.cpp / LTEngine")
    parser.add_argument("--backend", choices=["ollama", "openai_compat", "ltengine", "libretranslate"], default="ollama")
    parser.add_argument("--url", default="http://localhost:11434")
    parser.add_argument("--model", default="gemma3:4b")
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--tone", default="natural e fluente")
    parser.add_argument("--glossary-json", default=None)
    parser.add_argument("--text", required=True)
    args = parser.parse_args()

    glossary = json.loads(args.glossary_json) if args.glossary_json else None
    client = LocalLLMTranslator(backend=args.backend, base_url=args.url, model=args.model)
    print(client.translate(args.text, args.src, args.tgt, glossary=glossary, tone=args.tone))


if __name__ == "__main__":
    main()
```

## `07_subtitle_srt_vtt_translator/subtitle_ai_translator.py`
```python
"""
Tradutor Completo de Legendas (.SRT e .VTT) com preservação exata de timestamps em milissegundos.
Suporta Argos Translate, NLLB-200, Ollama e modo bilíngue opcional.
"""

import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List


@dataclass
class SubtitleCue:
    index: str
    timestamp: str
    lines: List[str]


SRT_TIME_RE = re.compile(r"\d{2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,.]\d{3}.*")


def parse_subtitles(raw_text: str) -> tuple[bool, List[SubtitleCue]]:
    is_vtt = raw_text.lstrip().startswith("WEBVTT")
    normalized = raw_text.replace("\r\n", "\n").strip()
    if is_vtt:
        normalized = re.sub(r"^WEBVTT[^\n]*\n+", "", normalized)

    blocks = re.split(r"\n{2,}", normalized)
    cues: List[SubtitleCue] = []
    auto_idx = 1
    for block in blocks:
        lines = [ln for ln in block.split("\n") if ln.strip() != ""]
        if not lines:
            continue
        if len(lines) >= 2 and SRT_TIME_RE.match(lines[1]):
            cues.append(SubtitleCue(index=lines[0], timestamp=lines[1], lines=lines[2:]))
        elif SRT_TIME_RE.match(lines[0]):
            cues.append(SubtitleCue(index=str(auto_idx), timestamp=lines[0], lines=lines[1:]))
        auto_idx += 1
    return is_vtt, cues


def render_subtitles(cues: List[SubtitleCue], as_vtt: bool = False) -> str:
    out_blocks: List[str] = ["WEBVTT"] if as_vtt else []
    for i, cue in enumerate(cues, start=1):
        ts = cue.timestamp.replace(",", ".") if as_vtt else cue.timestamp.replace(".", ",")
        body = "\n".join(cue.lines)
        out_blocks.append(f"{ts}\n{body}" if as_vtt else f"{i}\n{ts}\n{body}")
    return "\n\n".join(out_blocks) + "\n"


def wrap_subtitle_line(text: str, max_chars_per_line: int = 42) -> List[str]:
    clean = " ".join(text.split())
    if len(clean) <= max_chars_per_line:
        return [clean]
    mid = len(clean) // 2
    split_pos = clean.rfind(" ", 0, mid + 8)
    if split_pos == -1:
        split_pos = clean.find(" ", mid)
    if split_pos != -1:
        return [clean[:split_pos].strip(), clean[split_pos:].strip()]
    return [clean]


def translate_subtitle_file(
    input_path: str,
    output_path: str,
    translate_fn: Callable[[List[str]], List[str]],
    batch_size: int = 16,
    force_vtt: bool | None = None,
    bilingual: bool = False,
) -> None:
    raw = Path(input_path).read_text(encoding="utf-8-sig")
    is_vtt, cues = parse_subtitles(raw)
    as_vtt = is_vtt if force_vtt is None else force_vtt

    joined_texts = [" ".join(c.lines) for c in cues]
    translated_all: List[str] = []
    for i in range(0, len(joined_texts), batch_size):
        translated_all.extend(translate_fn(joined_texts[i : i + batch_size]))

    for cue, orig, translated_line in zip(cues, joined_texts, translated_all):
        wrapped = wrap_subtitle_line(translated_line)
        cue.lines = wrapped + [orig] if bilingual else wrapped

    Path(output_path).write_text(render_subtitles(cues, as_vtt=as_vtt), encoding="utf-8")
    print(f"[Subtitles] {len(cues)} legendas salvas em {output_path}")


def build_engine(engine_name: str, src: str, tgt: str, model: str | None = None) -> Callable[[List[str]], List[str]]:
    import sys
    root = Path(__file__).resolve().parents[1]
    if engine_name == "argos":
        import argostranslate.translate
        return lambda batch: [argostranslate.translate.translate(t, src, tgt) for t in batch]
    if engine_name == "nllb":
        sys.path.append(str(root / "01_nllb_200_meta"))
        from nllb_translator import NLLB200Translator
        tr = NLLB200Translator(model_name=model or "facebook/nllb-200-distilled-600M")
        return lambda batch: tr.translate_batch(batch, src_lang=src, tgt_lang=tgt)
    if engine_name == "ollama":
        sys.path.append(str(root / "06_local_llm_translator"))
        from ollama_ltengine_client import LocalLLMTranslator
        client = LocalLLMTranslator(backend="ollama", model=model or "gemma3:4b")
        return lambda batch: client.translate_batch(batch, src_lang=src, tgt_lang=tgt)
    raise ValueError("Engine suportada: argos, nllb ou ollama")


def main():
    parser = argparse.ArgumentParser(description="Tradutor Open-Source de Legendas .SRT / .VTT")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--engine", choices=["argos", "nllb", "ollama"], default="argos")
    parser.add_argument("--model", default=None)
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--bilingual", action="store_true")
    args = parser.parse_args()

    fn = build_engine(args.engine, args.src, args.tgt, args.model)
    translate_subtitle_file(
        args.input, args.output, fn, force_vtt=args.output.lower().endswith(".vtt"), bilingual=args.bilingual
    )


if __name__ == "__main__":
    main()
```

## `08_browser_web_translator/index.html`
```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Open-Source AI Translator v3 (Navegador ONNX / WebGPU + API Local)</title>
  <style>
    :root { --bg: #0f172a; --card: #1e293b; --text: #f8fafc; --accent: #38bdf8; --muted: #94a3b8; }
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--text); padding: 24px; }
    .container { max-width: 1020px; margin: 0 auto; background: var(--card); border-radius: 14px; padding: 24px; box-shadow: 0 12px 30px rgba(0,0,0,0.4); }
    h1 { margin-top: 0; font-size: 1.45rem; }
    .row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 16px; }
    .controls { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-bottom: 12px; }
    select, input, button, textarea { background: #0b1220; color: var(--text); border: 1px solid #334155; border-radius: 8px; padding: 10px; font-size: 0.95rem; }
    textarea { width: 100%; height: 220px; resize: vertical; line-height: 1.5; }
    button { background: var(--accent); color: #082f49; font-weight: 700; border: none; cursor: pointer; padding: 10px 18px; }
    button:disabled { opacity: 0.5; cursor: wait; }
    .status { font-size: 0.85rem; color: var(--muted); margin-top: 10px; }
    @media (max-width: 720px) { .row { grid-template-columns: 1fr; } }
  </style>
</head>
<body>
  <div class="container">
    <h1>Tradutor IA Open-Source no Navegador v3 (Transformers.js ONNX + API Unificada)</h1>
    <div class="controls">
      <label>Motor:
        <select id="engine">
          <option value="browser_nllb">Navegador 100% Local — NLLB-200 ONNX (200 idiomas)</option>
          <option value="browser_opus_en_pt">Navegador Leve — OPUS-MT ONNX (EN -> Romance/PT)</option>
          <option value="fastapi_local">API Unificada Local (http://localhost:8080/translate)</option>
          <option value="libretranslate">LibreTranslate / LTEngine Local (http://localhost:5000)</option>
        </select>
      </label>
      <label>Origem:
        <select id="srcLang">
          <option value="eng_Latn|en" selected>Inglês</option>
          <option value="por_Latn|pt">Português</option>
          <option value="spa_Latn|es">Espanhol</option>
          <option value="jpn_Jpan|ja">Japonês</option>
          <option value="fra_Latn|fr">Francês</option>
        </select>
      </label>
      <label>Destino:
        <select id="tgtLang">
          <option value="por_Latn|pt" selected>Português</option>
          <option value="eng_Latn|en">Inglês</option>
          <option value="spa_Latn|es">Espanhol</option>
          <option value="jpn_Jpan|ja">Japonês</option>
          <option value="fra_Latn|fr">Francês</option>
        </select>
      </label>
      <button id="translateBtn">Traduzir Agora</button>
    </div>

    <div class="row">
      <div>
        <label for="inputText">Texto Original</label>
        <textarea id="inputText">Open-source AI models can now translate directly inside your browser with WebAssembly and WebGPU.</textarea>
      </div>
      <div>
        <label for="outputText">Tradução</label>
        <textarea id="outputText" readonly placeholder="A tradução aparecerá aqui..."></textarea>
      </div>
    </div>
    <div class="status" id="status">Pronto. No modo Navegador, os pesos ONNX ficam em cache local após o primeiro carregamento.</div>
  </div>
  <script type="module" src="./translator_app.js"></script>
</body>
</html>
```

## `08_browser_web_translator/translator_app.js`
```javascript
import { pipeline } from "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.1.2";

const engineEl = document.getElementById("engine");
const srcEl = document.getElementById("srcLang");
const tgtEl = document.getElementById("tgtLang");
const inputEl = document.getElementById("inputText");
const outputEl = document.getElementById("outputText");
const statusEl = document.getElementById("status");
const btn = document.getElementById("translateBtn");

const pipelineCache = {};

async function loadPipeline(modelId) {
  if (!pipelineCache[modelId]) {
    statusEl.textContent = `Carregando modelo ${modelId} (ONNX q8) no navegador...`;
    pipelineCache[modelId] = await pipeline("translation", modelId, {
      dtype: "q8",
      progress_callback: (data) => {
        if (data.status === "progress") {
          statusEl.textContent = `Baixando ${data.file}: ${Math.round(data.progress)}%`;
        }
      },
    });
  }
  return pipelineCache[modelId];
}

async function callLocalApi(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(`Erro HTTP ${res.status} em ${url}`);
  const data = await res.json();
  return data.translatedText;
}

btn.addEventListener("click", async () => {
  const text = inputEl.value.trim();
  if (!text) return;

  const [srcNllb, srcIso] = srcEl.value.split("|");
  const [tgtNllb, tgtIso] = tgtEl.value.split("|");

  btn.disabled = true;
  outputEl.value = "";
  const t0 = performance.now();

  try {
    if (engineEl.value === "browser_nllb") {
      const translator = await loadPipeline("Xenova/nllb-200-distilled-600M");
      statusEl.textContent = "Traduzindo localmente com NLLB-200...";
      const output = await translator(text, { src_lang: srcNllb, tgt_lang: tgtNllb });
      outputEl.value = output[0].translation_text;
    } else if (engineEl.value === "browser_opus_en_pt") {
      const translator = await loadPipeline("Xenova/opus-mt-en-ROMANCE");
      statusEl.textContent = "Traduzindo localmente com OPUS-MT...";
      const output = await translator(`>>pt<< ${text}`);
      outputEl.value = output[0].translation_text;
    } else if (engineEl.value === "fastapi_local") {
      statusEl.textContent = "Consultando API Unificada local (FastAPI)...";
      outputEl.value = await callLocalApi("http://localhost:8080/translate", {
        q: text, source: srcIso, target: tgtIso, engine: "argos",
      });
    } else {
      statusEl.textContent = "Consultando servidor local LibreTranslate / LTEngine...";
      outputEl.value = await callLocalApi("http://localhost:5000/translate", {
        q: text, source: srcIso, target: tgtIso, format: "text",
      });
    }
    statusEl.textContent = `Concluído em ${((performance.now() - t0) / 1000).toFixed(2)}s.`;
  } catch (err) {
    statusEl.textContent = `Erro: ${err.message}`;
  } finally {
    btn.disabled = false;
  }
});
```

## `09_unified_fastapi_server/api_server.py`
```python
"""
API REST Unificada (FastAPI) v3.0 compatível com LibreTranslate + Extensão MV3 + Catálogo + Avaliação.
Execute com:
  uvicorn api_server:app --app-dir 09_unified_fastapi_server --host 0.0.0.0 --port 8080 --reload
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
for sub in (
    "01_nllb_200_meta",
    "02_argos_offline",
    "03_opus_mt_marian",
    "06_local_llm_translator",
    "10_madlad400_and_m2m100",
    "14_evaluation_bleu_chrf_comet",
    "18_hunyuan_mt_and_glossary",
    "21_agentic_multi_pass_translator",
    "23_translategemma_and_seedx",
):
    sys.path.append(str(ROOT / sub))

app = FastAPI(title="Open-Source AI Translation & Training Unified API", version="4.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_MODEL_CACHE: Dict[str, object] = {}


class TranslateRequest(BaseModel):
    q: str
    source: str = "en"
    target: str = "pt"
    engine: str = "argos"
    model: Optional[str] = None
    glossary: Optional[Dict[str, str]] = None


class EvaluateRequest(BaseModel):
    hypotheses: List[str]
    references: List[str]


@app.get("/health")
def health():
    return {"status": "ok", "version": "4.0.0", "loaded_engines": list(_MODEL_CACHE.keys())}


@app.get("/catalog")
def get_catalog(category: Optional[str] = None, trainable_only: bool = False):
    catalog_file = ROOT / "catalog" / "ai_translation_training_catalog.json"
    data = json.loads(catalog_file.read_text(encoding="utf-8"))
    projects = data["projects"]
    if category:
        projects = [p for p in projects if p["category"] == category]
    if trainable_only:
        projects = [p for p in projects if p.get("supports_training")]
    return {"total": len(projects), "projects": projects}


@app.get("/languages")
def languages():
    return [
        {"code": "pt", "name": "Portuguese"},
        {"code": "en", "name": "English"},
        {"code": "es", "name": "Spanish"},
        {"code": "fr", "name": "French"},
        {"code": "de", "name": "German"},
        {"code": "ja", "name": "Japanese"},
        {"code": "zh", "name": "Chinese"},
    ]


@app.post("/translate")
def translate(req: TranslateRequest):
    engine = req.engine.lower()
    try:
        if engine == "argos":
            from argos_offline_translator import translate_offline
            translated = translate_offline(req.q, req.source, req.target)

        elif engine == "nllb":
            from nllb_translator import NLLB200Translator
            key = f"nllb:{req.model or 'default'}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = NLLB200Translator(
                    model_name=req.model or "facebook/nllb-200-distilled-600M"
                )
            translated = _MODEL_CACHE[key].translate_text(req.q, req.source, req.target)

        elif engine == "opus":
            from opus_mt_translator import OpusMTTranslator
            key = f"opus:{req.source}-{req.target}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = OpusMTTranslator(req.source, req.target, req.model)
            translated = _MODEL_CACHE[key].translate([req.q])[0]

        elif engine == "ollama":
            from ollama_ltengine_client import LocalLLMTranslator
            client = LocalLLMTranslator(backend="ollama", model=req.model or "gemma3:4b")
            translated = client.translate(req.q, req.source, req.target, glossary=req.glossary)

        elif engine == "madlad400":
            from madlad_m2m_translator import MADLAD400Translator
            key = f"madlad:{req.model or 'google/madlad400-3b-mt'}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = MADLAD400Translator(req.model or "google/madlad400-3b-mt")
            translated = _MODEL_CACHE[key].translate([req.q], tgt_lang=req.target)[0]

        elif engine == "m2m100":
            from madlad_m2m_translator import M2M100Translator
            key = f"m2m100:{req.model or 'facebook/m2m100_418M'}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = M2M100Translator(req.model or "facebook/m2m100_418M")
            translated = _MODEL_CACHE[key].translate([req.q], src_lang=req.source, tgt_lang=req.target)[0]

        elif engine == "hunyuan_mt":
            from hunyuan_mt_translator import HunyuanMTTranslator
            key = f"hymt:{req.model or 'tencent/HY-MT1.5-1.8B'}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = HunyuanMTTranslator(req.model or "tencent/HY-MT1.5-1.8B")
            translated = _MODEL_CACHE[key].translate(req.q, target_language=req.target, glossary=req.glossary)

        elif engine == "agentic":
            from agentic_translation_pipeline import AgenticTranslationWorkflow
            wf = AgenticTranslationWorkflow(model=req.model or "gemma3:4b")
            result = wf.run(req.q, src_lang=req.source, tgt_lang=req.target, glossary=req.glossary)
            translated = result["final_translation"]

        elif engine == "translategemma":
            from translategemma_seedx_translator import TranslateGemmaClient
            client = TranslateGemmaClient(model=req.model or "translategemma:4b")
            translated = client.translate_text(req.q, src_lang=req.source, tgt_lang=req.target)

        elif engine == "seedx":
            from translategemma_seedx_translator import SeedX7BTranslator
            key = f"seedx:{req.model or 'ByteDance-Seed/Seed-X-PPO-7B'}"
            if key not in _MODEL_CACHE:
                _MODEL_CACHE[key] = SeedX7BTranslator(req.model or "ByteDance-Seed/Seed-X-PPO-7B")
            translated = _MODEL_CACHE[key].translate(req.q, tgt_lang=req.target)

        else:
            raise HTTPException(status_code=400, detail=f"Motor não suportado: {engine}")

        return {"translatedText": translated, "engine": engine}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/evaluate")
def evaluate(req: EvaluateRequest):
    from evaluate_translations import compute_lexical_metrics
    return compute_lexical_metrics(req.hypotheses, req.references)


@app.post("/translate_file")
async def translate_file(
    file: UploadFile = File(...),
    source: str = Form("en"),
    target: str = Form("pt"),
    engine: str = Form("argos"),
):
    content = (await file.read()).decode("utf-8", errors="replace")
    res = translate(TranslateRequest(q=content, source=source, target=target, engine=engine))
    return {"filename": file.filename, "translatedText": res["translatedText"], "engine": engine}
```

## `10_madlad400_and_m2m100/madlad_m2m_translator.py`
```python
"""
Tradutores Multilíngues Avançados Open-Source:
  1) Google MADLAD-400 (Apache-2.0, 400+ idiomas, arquitetura T5)
  2) Meta M2M-100 (MIT, 100 idiomas sem pivô em inglês)
"""

import argparse
from typing import List
import torch
from transformers import (
    M2M100ForConditionalGeneration,
    M2M100Tokenizer,
    T5ForConditionalGeneration,
    T5Tokenizer,
)


class MADLAD400Translator:
    def __init__(self, model_name: str = "google/madlad400-3b-mt", use_fp16: bool = True):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if (use_fp16 and self.device == "cuda") else torch.float32
        self.tokenizer = T5Tokenizer.from_pretrained(model_name)
        self.model = T5ForConditionalGeneration.from_pretrained(model_name, torch_dtype=dtype).to(self.device)
        self.model.eval()

    @torch.inference_mode()
    def translate(self, texts: List[str], tgt_lang: str = "pt", max_new_tokens: int = 512) -> List[str]:
        prefixed = [f"<2{tgt_lang}> {t}" for t in texts]
        encoded = self.tokenizer(prefixed, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(self.device)
        outputs = self.model.generate(**encoded, max_new_tokens=max_new_tokens, num_beams=4)
        return self.tokenizer.batch_decode(outputs, skip_special_tokens=True)


class M2M100Translator:
    def __init__(self, model_name: str = "facebook/m2m100_418M", use_fp16: bool = True):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if (use_fp16 and self.device == "cuda") else torch.float32
        self.tokenizer = M2M100Tokenizer.from_pretrained(model_name)
        self.model = M2M100ForConditionalGeneration.from_pretrained(model_name, torch_dtype=dtype).to(self.device)
        self.model.eval()

    @torch.inference_mode()
    def translate(self, texts: List[str], src_lang: str = "en", tgt_lang: str = "pt", max_new_tokens: int = 512) -> List[str]:
        self.tokenizer.src_lang = src_lang
        encoded = self.tokenizer(texts, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(self.device)
        forced_bos = self.tokenizer.get_lang_id(tgt_lang)
        outputs = self.model.generate(**encoded, forced_bos_token_id=forced_bos, max_new_tokens=max_new_tokens, num_beams=4)
        return self.tokenizer.batch_decode(outputs, skip_special_tokens=True)


def main():
    parser = argparse.ArgumentParser(description="Tradutor Google MADLAD-400 e Meta M2M-100")
    parser.add_argument("--family", choices=["madlad", "m2m100"], default="m2m100")
    parser.add_argument("--model", default=None)
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--text", default="Open-source multilingual AI connects over four hundred languages.")
    args = parser.parse_args()

    if args.family == "madlad":
        print(MADLAD400Translator(args.model or "google/madlad400-3b-mt").translate([args.text], tgt_lang=args.tgt)[0])
    else:
        print(M2M100Translator(args.model or "facebook/m2m100_418M").translate([args.text], args.src, args.tgt)[0])


if __name__ == "__main__":
    main()
```

## `11_training_nllb_marian_finetune/train_seq2seq_mt.py`
```python
"""
Pipeline Completo de Treinamento / Fine-Tuning Seq2Seq (NLLB-200, MarianMT, M2M-100)
com avaliação automática SacreBLEU e chrF++ por época.
"""

import argparse
import numpy as np
import torch
import sacrebleu
from datasets import load_dataset
from transformers import (
    AutoModelForSeq2SeqLM,
    AutoTokenizer,
    DataCollatorForSeq2Seq,
    Seq2SeqTrainer,
    Seq2SeqTrainingArguments,
)


def train_seq2seq(args: argparse.Namespace) -> None:
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model)

    if hasattr(tokenizer, "src_lang") and args.src_lang:
        tokenizer.src_lang = args.src_lang
    if hasattr(tokenizer, "tgt_lang") and args.tgt_lang:
        tokenizer.tgt_lang = args.tgt_lang

    data_files = {"train": args.train_file}
    if args.val_file:
        data_files["validation"] = args.val_file

    ext = "json" if args.train_file.endswith((".json", ".jsonl")) else "csv"
    raw_datasets = load_dataset(ext, data_files=data_files)

    def preprocess(examples):
        model_inputs = tokenizer(examples[args.src_col], max_length=args.max_length, truncation=True)
        labels = tokenizer(text_target=examples[args.tgt_col], max_length=args.max_length, truncation=True)
        model_inputs["labels"] = labels["input_ids"]
        return model_inputs

    tokenized = raw_datasets.map(preprocess, batched=True, remove_columns=raw_datasets["train"].column_names)
    data_collator = DataCollatorForSeq2Seq(tokenizer=tokenizer, model=model)

    def compute_metrics(eval_preds):
        preds, labels = eval_preds
        if isinstance(preds, tuple):
            preds = preds[0]
        decoded_preds = [p.strip() for p in tokenizer.batch_decode(preds, skip_special_tokens=True)]
        labels = np.where(labels != -100, labels, tokenizer.pad_token_id)
        flat_refs = [l.strip() for l in tokenizer.batch_decode(labels, skip_special_tokens=True)]
        bleu = sacrebleu.corpus_bleu(decoded_preds, [flat_refs]).score
        chrf = sacrebleu.corpus_chrf(decoded_preds, [flat_refs], word_order=2).score
        return {"bleu": round(bleu, 4), "chrf++": round(chrf, 4)}

    training_args = Seq2SeqTrainingArguments(
        output_dir=args.output_dir,
        eval_strategy="epoch" if "validation" in tokenized else "no",
        save_strategy="epoch",
        learning_rate=args.lr,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        weight_decay=0.01,
        num_train_epochs=args.epochs,
        predict_with_generate=True,
        generation_max_length=args.max_length,
        fp16=torch.cuda.is_available() and not args.no_fp16,
        logging_steps=20,
        save_total_limit=2,
        load_best_model_at_end=("validation" in tokenized),
        metric_for_best_model="chrf++",
        report_to="none",
    )

    trainer = Seq2SeqTrainer(
        model=model,
        args=training_args,
        train_dataset=tokenized["train"],
        eval_dataset=tokenized.get("validation"),
        processing_class=tokenizer,
        data_collator=data_collator,
        compute_metrics=compute_metrics if "validation" in tokenized else None,
    )
    trainer.train()
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print(f"[Train-Seq2Seq] Checkpoint salvo em: {args.output_dir}")


def main():
    parser = argparse.ArgumentParser(description="Fine-Tuning de NLLB-200 / MarianMT / M2M-100")
    parser.add_argument("--model", default="facebook/nllb-200-distilled-600M")
    parser.add_argument("--train-file", required=True)
    parser.add_argument("--val-file", default=None)
    parser.add_argument("--src-col", default="source")
    parser.add_argument("--tgt-col", default="target")
    parser.add_argument("--src-lang", default="eng_Latn")
    parser.add_argument("--tgt-lang", default="por_Latn")
    parser.add_argument("--output-dir", default="./checkpoints/seq2seq_mt")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--grad-accum", type=int, default=2)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--max-length", type=int, default=256)
    parser.add_argument("--no-fp16", action="store_true")
    train_seq2seq(parser.parse_args())


if __name__ == "__main__":
    main()
```

## `12_training_llm_lora_qlora/train_llm_translation_lora.py`
```python
"""
Pipeline de Fine-Tuning LoRA / QLoRA (4-bit) para LLMs Tradutores Open-Source:
  - Qwen2.5-Instruct, Gemma, Llama-3, Tencent HY-MT, Unbabel Tower, ALMA
"""

import argparse
import torch
from datasets import load_dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    DataCollatorForLanguageModeling,
    Trainer,
    TrainingArguments,
)


def format_translation_sample(source_text: str, target_text: str, src_name: str, tgt_name: str) -> str:
    return (
        f"### Instrução:\nTraduza o texto a seguir de {src_name} para {tgt_name} "
        f"com fidelidade terminológica e fluidez natural.\n\n"
        f"### Origem ({src_name}):\n{source_text}\n\n"
        f"### Tradução ({tgt_name}):\n{target_text}"
    )


def train_lora(args: argparse.Namespace) -> None:
    tokenizer = AutoTokenizer.from_pretrained(args.model, use_fast=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    quant_config = None
    if args.use_4bit:
        quant_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
        )

    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        quantization_config=quant_config,
        device_map="auto" if torch.cuda.is_available() else None,
        torch_dtype=torch.float16 if (torch.cuda.is_available() and not args.use_4bit) else None,
    )
    if args.use_4bit:
        model = prepare_model_for_kbit_training(model)

    lora_config = LoraConfig(
        r=args.lora_r,
        lora_alpha=args.lora_alpha,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    ext = "json" if args.train_file.endswith((".json", ".jsonl")) else "csv"
    dataset = load_dataset(ext, data_files={"train": args.train_file})["train"]

    def tokenize_fn(example):
        text = format_translation_sample(
            example[args.src_col], example[args.tgt_col], args.src_name, args.tgt_name
        ) + tokenizer.eos_token
        return tokenizer(text, truncation=True, max_length=args.max_length, padding="max_length")

    tokenized_ds = dataset.map(tokenize_fn, remove_columns=dataset.column_names)
    trainer = Trainer(
        model=model,
        args=TrainingArguments(
            output_dir=args.output_dir,
            num_train_epochs=args.epochs,
            per_device_train_batch_size=args.batch_size,
            gradient_accumulation_steps=args.grad_accum,
            learning_rate=args.lr,
            fp16=torch.cuda.is_available() and not torch.cuda.is_bf16_supported(),
            bf16=torch.cuda.is_available() and torch.cuda.is_bf16_supported(),
            logging_steps=10,
            save_strategy="epoch",
            optim="paged_adamw_8bit" if args.use_4bit else "adamw_torch",
            report_to="none",
        ),
        train_dataset=tokenized_ds,
        data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False),
    )
    trainer.train()
    model.save_pretrained(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print(f"[Train-LoRA] Adaptador LoRA salvo em: {args.output_dir}")


def main():
    parser = argparse.ArgumentParser(description="Treinamento LoRA/QLoRA de LLM para Tradução")
    parser.add_argument("--model", default="Qwen/Qwen2.5-3B-Instruct")
    parser.add_argument("--train-file", required=True)
    parser.add_argument("--src-col", default="source")
    parser.add_argument("--tgt-col", default="target")
    parser.add_argument("--src-name", default="Inglês")
    parser.add_argument("--tgt-name", default="Português do Brasil")
    parser.add_argument("--output-dir", default="./checkpoints/llm_translation_lora")
    parser.add_argument("--use-4bit", action="store_true")
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--grad-accum", type=int, default=4)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--max-length", type=int, default=512)
    train_lora(parser.parse_args())


if __name__ == "__main__":
    main()
```

## `13_dataset_cleaner_and_builder/prepare_parallel_corpus.py`
```python
"""
Pipeline de Curadoria e Limpeza de Corpus Paralelo para Treinamento NMT / LLM.
Exporta formatos Hugging Face (.jsonl), OpenNMT/Marian (.src/.tgt) e ShareGPT (LLaMA-Factory).
"""

import argparse
import csv
import json
import random
import re
import unicodedata
from pathlib import Path
from typing import Dict, List, Tuple


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"\s+", " ", text).strip()


def load_parallel_pairs(input_path: Path, src_col: str = "source", tgt_col: str = "target") -> List[Tuple[str, str]]:
    suffix = input_path.suffix.lower()
    pairs: List[Tuple[str, str]] = []
    if suffix == ".jsonl":
        for line in input_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                obj = json.loads(line)
                pairs.append((str(obj.get(src_col, "")), str(obj.get(tgt_col, ""))))
    elif suffix in (".csv", ".tsv"):
        with input_path.open("r", encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t" if suffix == ".tsv" else ","):
                pairs.append((str(row.get(src_col, "")), str(row.get(tgt_col, ""))))
    else:
        raise ValueError(f"Formato não suportado: {suffix}")
    return pairs


def clean_corpus(
    pairs: List[Tuple[str, str]],
    min_chars: int = 2,
    max_chars: int = 1200,
    max_len_ratio: float = 2.8,
    drop_identical: bool = True,
) -> Tuple[List[Tuple[str, str]], Dict[str, int]]:
    stats = {
        "input_total": len(pairs),
        "dropped_empty_or_length": 0,
        "dropped_ratio": 0,
        "dropped_identical": 0,
        "dropped_duplicates": 0,
        "kept": 0,
    }
    seen = set()
    cleaned: List[Tuple[str, str]] = []
    for raw_src, raw_tgt in pairs:
        src, tgt = normalize_text(raw_src), normalize_text(raw_tgt)
        if len(src) < min_chars or len(tgt) < min_chars or len(src) > max_chars or len(tgt) > max_chars:
            stats["dropped_empty_or_length"] += 1
            continue
        if max(len(src), len(tgt)) / max(1, min(len(src), len(tgt))) > max_len_ratio:
            stats["dropped_ratio"] += 1
            continue
        if drop_identical and src.lower() == tgt.lower():
            stats["dropped_identical"] += 1
            continue
        key = (src, tgt)
        if key in seen:
            stats["dropped_duplicates"] += 1
            continue
        seen.add(key)
        cleaned.append(key)
    stats["kept"] = len(cleaned)
    return cleaned, stats


def split_and_export(
    cleaned: List[Tuple[str, str]],
    output_dir: Path,
    val_ratio: float = 0.1,
    test_ratio: float = 0.1,
    seed: int = 42,
    target_language_name: str = "Portuguese",
) -> Dict[str, int]:
    output_dir.mkdir(parents=True, exist_ok=True)
    items = list(cleaned)
    random.Random(seed).shuffle(items)

    n = len(items)
    n_test = max(1, int(n * test_ratio)) if n >= 10 else 0
    n_val = max(1, int(n * val_ratio)) if n >= 5 else 0
    n_train = n - n_val - n_test

    splits = {"train": items[:n_train], "val": items[n_train : n_train + n_val], "test": items[n_train + n_val :]}
    counts: Dict[str, int] = {}

    for split_name, rows in splits.items():
        counts[split_name] = len(rows)
        sharegpt_rows = []
        with (
            (output_dir / f"{split_name}.jsonl").open("w", encoding="utf-8") as fj,
            (output_dir / f"{split_name}.src").open("w", encoding="utf-8") as fs,
            (output_dir / f"{split_name}.tgt").open("w", encoding="utf-8") as ft,
        ):
            for s, t in rows:
                fj.write(json.dumps({"source": s, "target": t}, ensure_ascii=False) + "\n")
                fs.write(s + "\n")
                ft.write(t + "\n")
                sharegpt_rows.append(
                    {
                        "conversations": [
                            {
                                "from": "human",
                                "value": f"Translate the following segment into {target_language_name}, without additional explanation.\n\n{s}",
                            },
                            {"from": "gpt", "value": t},
                        ]
                    }
                )
        (output_dir / f"{split_name}_sharegpt.json").write_text(
            json.dumps(sharegpt_rows, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return counts


def main():
    parser = argparse.ArgumentParser(description="Curadoria e Split de Corpus Paralelo para Treinamento NMT/LLM")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output-dir", default="./prepared_corpus")
    parser.add_argument("--src-col", default="source")
    parser.add_argument("--tgt-col", default="target")
    parser.add_argument("--val-ratio", type=float, default=0.1)
    parser.add_argument("--test-ratio", type=float, default=0.1)
    parser.add_argument("--max-ratio", type=float, default=2.8)
    args = parser.parse_args()

    pairs = load_parallel_pairs(Path(args.input), args.src_col, args.tgt_col)
    cleaned, stats = clean_corpus(pairs, max_len_ratio=args.max_ratio)
    split_counts = split_and_export(cleaned, Path(args.output_dir), args.val_ratio, args.test_ratio)
    summary = {"cleaning_stats": stats, "splits": split_counts}
    (Path(args.output_dir) / "corpus_report.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
```

## `14_evaluation_bleu_chrf_comet/evaluate_translations.py`
```python
"""
Benchmark Científico de Qualidade de Tradução Open-Source (SacreBLEU + Unbabel COMET).
"""

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


def _fallback_token_f1(hyps: List[str], refs: List[str]) -> float:
    scores = []
    for h, r in zip(hyps, refs):
        ht, rt = set(h.lower().split()), set(r.lower().split())
        if not ht or not rt:
            scores.append(0.0)
            continue
        inter = len(ht & rt)
        p, rec = inter / len(ht), inter / len(rt)
        scores.append(2 * p * rec / (p + rec) if (p + rec) else 0.0)
    return round(100.0 * sum(scores) / max(1, len(scores)), 4)


def compute_lexical_metrics(hypotheses: List[str], references: List[str]) -> Dict[str, Any]:
    if len(hypotheses) != len(references):
        raise ValueError("O número de hipóteses e referências deve ser idêntico.")
    try:
        import sacrebleu
        bleu = sacrebleu.corpus_bleu(hypotheses, [references])
        chrf = sacrebleu.corpus_chrf(hypotheses, [references])
        chrfpp = sacrebleu.corpus_chrf(hypotheses, [references], word_order=2)
        ter = sacrebleu.corpus_ter(hypotheses, [references])
        return {
            "num_segments": len(hypotheses),
            "bleu": round(bleu.score, 4),
            "bleu_signature": str(bleu.get_signature()),
            "chrf": round(chrf.score, 4),
            "chrf++": round(chrfpp.score, 4),
            "ter": round(ter.score, 4),
        }
    except ImportError:
        return {
            "num_segments": len(hypotheses),
            "warning": "sacrebleu não instalado; exibindo Token-F1 aproximado.",
            "approx_token_f1": _fallback_token_f1(hypotheses, references),
        }


def compute_comet_score(
    sources: List[str],
    hypotheses: List[str],
    references: Optional[List[str]] = None,
    comet_model: str = "Unbabel/wmt22-comet-da",
) -> Dict[str, Any]:
    from comet import download_model, load_from_checkpoint
    model = load_from_checkpoint(download_model(comet_model))
    data = [{"src": s, "mt": h, **({"ref": references[i]} if references else {})} for i, (s, h) in enumerate(zip(sources, hypotheses))]
    output = model.predict(data, batch_size=16, gpus=0)
    return {
        "comet_model": comet_model,
        "system_score": round(float(output.system_score), 5),
        "segment_scores_sample": [round(float(x), 4) for x in output.scores[:10]],
    }


def main():
    parser = argparse.ArgumentParser(description="Avaliação Científica de Tradução (BLEU/chrF++/TER/COMET)")
    parser.add_argument("--hyp", required=True)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--src", default=None)
    parser.add_argument("--use-comet", action="store_true")
    parser.add_argument("--comet-model", default="Unbabel/wmt22-comet-da")
    parser.add_argument("--output-json", default=None)
    args = parser.parse_args()

    hyps = [l.strip() for l in Path(args.hyp).read_text(encoding="utf-8").splitlines()]
    refs = [l.strip() for l in Path(args.ref).read_text(encoding="utf-8").splitlines()]
    report: Dict[str, Any] = {"lexical": compute_lexical_metrics(hyps, refs)}
    if args.use_comet:
        if not args.src:
            raise ValueError("Informe --src para usar --use-comet.")
        srcs = [l.strip() for l in Path(args.src).read_text(encoding="utf-8").splitlines()]
        report["neural_comet"] = compute_comet_score(srcs, hyps, refs, args.comet_model)

    formatted = json.dumps(report, ensure_ascii=False, indent=2)
    print(formatted)
    if args.output_json:
        Path(args.output_json).write_text(formatted + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
```

## `15_training_configs_opennmt_marian/llama_factory_hunyuan_mt.yaml`
```yaml
# Configuração LLaMA-Factory para Fine-Tuning LoRA de HY-MT1.5 / Qwen2.5 em Tradução
model_name_or_path: tencent/HY-MT1.5-1.8B
stage: sft
do_train: true
finetuning_type: lora
lora_rank: 16
lora_alpha: 32
lora_dropout: 0.05
lora_target: all

dataset: custom_mt_sharegpt
template: default
cutoff_len: 1024
overwrite_cache: true
preprocessing_num_workers: 4

output_dir: ./checkpoints/hy_mt_1_8b_lora_pt
logging_steps: 10
save_steps: 200
plot_loss: true
overwrite_output_dir: true

per_device_train_batch_size: 4
gradient_accumulation_steps: 4
learning_rate: 1.5e-4
num_train_epochs: 3.0
lr_scheduler_type: cosine
warmup_ratio: 0.05
bf16: true
```

## `15_training_configs_opennmt_marian/marian_train_config.yml`
```yaml
# Configuração Pronta de Treinamento Transformer NMT — MarianNMT (C++ / CUDA)
model: ./run_marian/model.npz
type: transformer
train-sets:
  - ./prepared_corpus/train.src
  - ./prepared_corpus/train.tgt
valid-sets:
  - ./prepared_corpus/val.src
  - ./prepared_corpus/val.tgt
vocabs:
  - ./run_marian/vocab.spm
  - ./run_marian/vocab.spm

max-length: 150
mini-batch-fit: true
workspace: 6000
valid-freq: 1000
save-freq: 2500
disp-freq: 100
valid-metrics:
  - ce-mean-words
  - perplexity
  - bleu-detok
early-stopping: 10
beam-size: 6
normalize: 0.6

enc-depth: 6
dec-depth: 6
transformer-heads: 8
transformer-dim-ffn: 2048
transformer-dropout: 0.1
label-smoothing: 0.1
learn-rate: 0.0003
lr-warmup: 4000
lr-decay-inv-sqrt: 4000
optimizer-params: [0.9, 0.98, 1e-09]
clip-norm: 5
tied-embeddings-all: true
fp16: true
devices: [0]
seed: 42
```

## `15_training_configs_opennmt_marian/opennmt_transformer.yaml`
```yaml
# Configuração Pronta de Treinamento Transformer NMT — OpenNMT-py / Eole
save_data: ./run_opennmt/vocab_dump
src_vocab: ./run_opennmt/vocab.src
tgt_vocab: ./run_opennmt/vocab.tgt
share_vocab: true
overwrite: true

data:
  corpus_1:
    path_src: ./prepared_corpus/train.src
    path_tgt: ./prepared_corpus/train.tgt
    transforms: [sentencepiece, filtertoolong]
    weight: 1
  valid:
    path_src: ./prepared_corpus/val.src
    path_tgt: ./prepared_corpus/val.tgt
    transforms: [sentencepiece]

src_subword_model: ./run_opennmt/spm.model
tgt_subword_model: ./run_opennmt/spm.model
src_seq_length: 150
tgt_seq_length: 150

encoder_type: transformer
decoder_type: transformer
position_encoding: true
enc_layers: 6
dec_layers: 6
heads: 8
hidden_size: 512
word_vec_size: 512
transformer_ff: 2048
dropout_steps: [0]
dropout: [0.1]
attention_dropout: [0.1]

optim: adam
adam_beta2: 0.998
decay_method: noam
warmup_steps: 4000
learning_rate: 2.0
batch_type: tokens
batch_size: 4096
valid_batch_size: 2048
accum_count: [2]
label_smoothing: 0.1

save_model: ./run_opennmt/model_transformer
save_checkpoint_steps: 2500
valid_steps: 1000
train_steps: 50000
world_size: 1
gpu_ranks: [0]
```

## `15_training_configs_opennmt_marian/opusfilter_config.yaml`
```yaml
# Pipeline de Filtragem de Corpus Paralelo com Helsinki-NLP OpusFilter
common:
  output_directory: ./opus_filtered_en_pt

steps:
  - type: preprocess
    parameters:
      inputs:
        - ./prepared_corpus/train.src
        - ./prepared_corpus/train.tgt
      outputs:
        - clean.en.gz
        - clean.pt.gz
      preprocessors:
        - WhitespaceNormalizer: {}

  - type: filter
    parameters:
      inputs:
        - clean.en.gz
        - clean.pt.gz
      outputs:
        - filtered.en.gz
        - filtered.pt.gz
      filters:
        - LengthFilter:
            unit: word
            min_length: 2
            max_length: 120
        - LengthRatioFilter:
            unit: char
            threshold: 2.5
        - CharacterScoreFilter:
            scripts: [Latin, Latin]
            thresholds: [0.9, 0.9]
        - TerminalPunctuationFilter:
            threshold: -2
        - LanguageIDFilter:
            languages: [en, pt]
            id_method: langid
            thresholds: [0.5, 0.5]

  - type: remove_duplicates
    parameters:
      inputs:
        - filtered.en.gz
        - filtered.pt.gz
      outputs:
        - final_dedup.en.gz
        - final_dedup.pt.gz
```

## `15_training_configs_opennmt_marian/sample_parallel_en_pt.jsonl`
```json
{"source": "Open-source neural machine translation empowers developers worldwide.", "target": "A tradução automática neural de código aberto capacita desenvolvedores no mundo todo."}
{"source": "Keep all timestamps synchronized to the exact millisecond.", "target": "Mantenha todos os timestamps sincronizados no milissegundo exato."}
{"source": "Fine-tuning a pretrained multilingual model reduces training costs drastically.", "target": "Fazer o ajuste fino de um modelo multilíngue pré-treinado reduz drasticamente os custos de treinamento."}
{"source": "This engine runs completely offline on standard consumer hardware.", "target": "Este motor funciona totalmente offline em hardware doméstico comum."}
{"source": "Always validate translation quality using BLEU, chrF++, and COMET metrics.", "target": "Sempre valide a qualidade da tradução usando as métricas BLEU, chrF++ e COMET."}
{"source": "The wizard opened an ancient grimoire filled with forgotten runes.", "target": "O mago abriu um grimório antigo repleto de runas esquecidas."}
{"source": "Quantizing Transformer weights to INT8 accelerates CPU inference up to four times.", "target": "Quantizar os pesos do Transformer para INT8 acelera a inferência em CPU em até quatro vezes."}
{"source": "Preserve Markdown formatting, code blocks, and glossary terms untouched.", "target": "Preserve intactas a formatação Markdown, os blocos de código e os termos do glossário."}
{"source": "Parallel corpus cleaning removes noisy pairs and duplicate sentences before training.", "target": "A limpeza de corpus paralelo remove pares ruidosos e frases duplicadas antes do treinamento."}
{"source": "Modern browser runtimes execute WebAssembly and WebGPU models privately on the client.", "target": "Motores modernos de navegador executam modelos WebAssembly e WebGPU de forma privada no cliente."}
{"source": "Low-Rank Adaptation allows fine-tuning billion-parameter models on a single GPU.", "target": "A Adaptação de Baixa Classificação permite ajustar modelos de bilhões de parâmetros em uma única GPU."}
{"source": "Direct many-to-many models avoid translation errors caused by English pivoting.", "target": "Modelos diretos de muitos para muitos evitam erros de tradução causados pelo pivoteamento pelo inglês."}
{"source": "Open-source neural machine translation empowers developers worldwide.", "target": "A tradução automática neural de código aberto capacita desenvolvedores no mundo todo."}
{"source": "", "target": "Linha vazia que deve ser descartada na limpeza."}
```

## `16_github_cloner_script/clone_all_repos.ps1`
```powershell
$DestDir = "github_open_source_translation_suite_v4"
New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
Set-Location $DestDir

$Repos = @(
  "https://github.com/argosopentech/argos-translate.git",
  "https://github.com/LibreTranslate/LibreTranslate.git",
  "https://github.com/LibreTranslate/LTEngine.git",
  "https://github.com/Tencent-Hunyuan/HY-MT.git",
  "https://github.com/eole-nlp/eole.git",
  "https://github.com/OpenNMT/OpenNMT-py.git",
  "https://github.com/OpenNMT/CTranslate2.git",
  "https://github.com/facebookresearch/seamless_communication.git",
  "https://github.com/facebookresearch/fairseq.git",
  "https://github.com/facebookresearch/fairseq2.git",
  "https://github.com/Helsinki-NLP/Opus-MT.git",
  "https://github.com/Helsinki-NLP/OPUS-MT-train.git",
  "https://github.com/Helsinki-NLP/OpusFilter.git",
  "https://github.com/bitextor/bicleaner.git",
  "https://github.com/google/sentencepiece.git",
  "https://github.com/marian-nmt/marian.git",
  "https://github.com/awslabs/sockeye.git",
  "https://github.com/joeynmt/joeynmt.git",
  "https://github.com/dsfsi/mt-finetune-nllb.git",
  "https://github.com/barbaroo/finetune_translation.git",
  "https://github.com/hiyouga/LLaMA-Factory.git",
  "https://github.com/fe1ixxu/ALMA.git",
  "https://github.com/deep-spin/tower-eval.git",
  "https://github.com/Max-Lee-explore/agentic-ai-translation-company.git",
  "https://github.com/Unbabel/COMET.git",
  "https://github.com/mjpost/sacrebleu.git",
  "https://github.com/mozilla/translations.git",
  "https://github.com/huggingface/transformers.js.git",
  "https://github.com/MikkoParkkola/translate-browser-extension.git",
  "https://github.com/jammaru/sakutto.git",
  "https://github.com/fishjar/kiss-translator.git",
  "https://github.com/zyddnys/manga-image-translator.git",
  "https://github.com/jianchang512/pyvideotrans.git",
  "https://github.com/Huanshere/VideoLingo.git",
  "https://github.com/PDFMathTranslate/PDFMathTranslate.git",
  "https://github.com/yihong0618/bilingual_book_maker.git",
  "https://github.com/neosun100/translategemma.git",
  "https://github.com/ByteDance-Seed/Seed-X-7B.git",
  "https://github.com/ufal/SimulStreaming.git",
  "https://github.com/SYSTRAN/faster-whisper.git",
  "https://github.com/modernmt/modernmt.git",
  "https://github.com/funstory-ai/BabelDOC.git",
  "https://github.com/pot-app/pot-desktop.git",
  "https://github.com/FilipePS/Traduzir-paginas-web.git"
)

foreach ($repo in $Repos) {
  $name = [System.IO.Path]::GetFileNameWithoutExtension($repo)
  if (Test-Path $name) {
    Write-Host "[SKIP] $name já existe."
  } else {
    Write-Host "[CLONE] $repo"
    git clone --depth 1 $repo
  }
}

Write-Host "Concluído! Todos os 44 repositórios salvos em $(Get-Location)"
```

## `16_github_cloner_script/clone_all_repos.sh`
```bash
#!/usr/bin/env bash
set -euo pipefail

DEST_DIR="github_open_source_translation_suite_v4"
mkdir -p "$DEST_DIR"
cd "$DEST_DIR"

REPOS=(
  "https://github.com/argosopentech/argos-translate.git"
  "https://github.com/LibreTranslate/LibreTranslate.git"
  "https://github.com/LibreTranslate/LTEngine.git"
  "https://github.com/Tencent-Hunyuan/HY-MT.git"
  "https://github.com/eole-nlp/eole.git"
  "https://github.com/OpenNMT/OpenNMT-py.git"
  "https://github.com/OpenNMT/CTranslate2.git"
  "https://github.com/facebookresearch/seamless_communication.git"
  "https://github.com/facebookresearch/fairseq.git"
  "https://github.com/facebookresearch/fairseq2.git"
  "https://github.com/Helsinki-NLP/Opus-MT.git"
  "https://github.com/Helsinki-NLP/OPUS-MT-train.git"
  "https://github.com/Helsinki-NLP/OpusFilter.git"
  "https://github.com/bitextor/bicleaner.git"
  "https://github.com/google/sentencepiece.git"
  "https://github.com/marian-nmt/marian.git"
  "https://github.com/awslabs/sockeye.git"
  "https://github.com/joeynmt/joeynmt.git"
  "https://github.com/dsfsi/mt-finetune-nllb.git"
  "https://github.com/barbaroo/finetune_translation.git"
  "https://github.com/hiyouga/LLaMA-Factory.git"
  "https://github.com/fe1ixxu/ALMA.git"
  "https://github.com/deep-spin/tower-eval.git"
  "https://github.com/Max-Lee-explore/agentic-ai-translation-company.git"
  "https://github.com/Unbabel/COMET.git"
  "https://github.com/mjpost/sacrebleu.git"
  "https://github.com/mozilla/translations.git"
  "https://github.com/huggingface/transformers.js.git"
  "https://github.com/MikkoParkkola/translate-browser-extension.git"
  "https://github.com/jammaru/sakutto.git"
  "https://github.com/fishjar/kiss-translator.git"
  "https://github.com/zyddnys/manga-image-translator.git"
  "https://github.com/jianchang512/pyvideotrans.git"
  "https://github.com/Huanshere/VideoLingo.git"
  "https://github.com/PDFMathTranslate/PDFMathTranslate.git"
  "https://github.com/yihong0618/bilingual_book_maker.git"
  "https://github.com/neosun100/translategemma.git"
  "https://github.com/ByteDance-Seed/Seed-X-7B.git"
  "https://github.com/ufal/SimulStreaming.git"
  "https://github.com/SYSTRAN/faster-whisper.git"
  "https://github.com/modernmt/modernmt.git"
  "https://github.com/funstory-ai/BabelDOC.git"
  "https://github.com/pot-app/pot-desktop.git"
  "https://github.com/FilipePS/Traduzir-paginas-web.git"
)

for repo in "${REPOS[@]}"; do
  name=$(basename "$repo" .git)
  if [ -d "$name" ]; then
    echo "[SKIP] $name já existe."
  else
    echo "[CLONE] $repo"
    git clone --depth 1 "$repo"
  fi
done

echo "Concluído! Todos os 44 repositórios estão em: $(pwd)"
```

## `17_tests/test_suite_validation.py`
````python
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
````

## `18_hunyuan_mt_and_glossary/hunyuan_mt_translator.py`
```python
"""
Tradutor Open-Source Especializado: Tencent HY-MT1.5 (1.8B e 7B) / Hunyuan-MT.
Suporta recursos nativos do modelo:
  1) Tradução direta XX <=> XX (33+ idiomas)
  2) Intervenção terminológica (glossário forçado)
  3) Tradução contextual (parágrafo anterior de referência)
  4) Tradução com preservação de tags de formatação
Repositório oficial: https://github.com/Tencent-Hunyuan/HY-MT
"""

import argparse
import json
from typing import Dict, Optional


class HunyuanMTTranslator:
    def __init__(self, model_name: str = "tencent/HY-MT1.5-1.8B", use_fp16: bool = True):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._torch = torch
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.bfloat16 if (self.device == "cuda" and torch.cuda.is_bf16_supported()) else (
            torch.float16 if (use_fp16 and self.device == "cuda") else torch.float32
        )
        print(f"[HY-MT] Carregando {model_name} em {self.device} ({dtype})...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=dtype).to(self.device)
        self.model.eval()

    @staticmethod
    def build_prompt(
        text: str,
        target_language: str = "Portuguese",
        glossary: Optional[Dict[str, str]] = None,
        context: Optional[str] = None,
        preserve_format_tags: bool = False,
    ) -> str:
        parts = []
        if context:
            parts.append(f"{context}\nUse the context above only for reference; do not translate the context.")
        if glossary:
            terms = "\n".join(f"- {src} => {tgt}" for src, tgt in glossary.items())
            parts.append(f"Follow this mandatory terminology mapping:\n{terms}")
        if preserve_format_tags:
            parts.append("Preserve all inline markup tags exactly in their corresponding translated positions.")

        parts.append(
            f"Translate the following segment into {target_language}, without additional explanation.\n\n{text}"
        )
        return "\n\n".join(parts)

    def translate(
        self,
        text: str,
        target_language: str = "Portuguese",
        glossary: Optional[Dict[str, str]] = None,
        context: Optional[str] = None,
        preserve_format_tags: bool = False,
        max_new_tokens: int = 1024,
    ) -> str:
        prompt = self.build_prompt(text, target_language, glossary, context, preserve_format_tags)
        messages = [{"role": "user", "content": prompt}]
        with self._torch.inference_mode():
            if hasattr(self.tokenizer, "apply_chat_template"):
                inputs = self.tokenizer.apply_chat_template(
                    messages, tokenize=True, add_generation_prompt=True, return_tensors="pt"
                ).to(self.device)
                input_len = inputs.shape[-1]
                outputs = self.model.generate(
                    inputs,
                    max_new_tokens=max_new_tokens,
                    top_k=20,
                    top_p=0.6,
                    repetition_penalty=1.05,
                    temperature=0.7,
                    do_sample=True,
                )
                return self.tokenizer.decode(outputs[0][input_len:], skip_special_tokens=True).strip()

            encoded = self.tokenizer(prompt, return_tensors="pt").to(self.device)
            outputs = self.model.generate(**encoded, max_new_tokens=max_new_tokens)
            return self.tokenizer.decode(outputs[0][encoded["input_ids"].shape[-1]:], skip_special_tokens=True).strip()


def main():
    parser = argparse.ArgumentParser(description="Tradutor Tencent HY-MT1.5 Open Source")
    parser.add_argument("--model", default="tencent/HY-MT1.5-1.8B")
    parser.add_argument("--tgt", default="Portuguese")
    parser.add_argument("--context", default=None)
    parser.add_argument("--glossary-json", default=None)
    parser.add_argument("--preserve-tags", action="store_true")
    parser.add_argument("--text", required=True)
    args = parser.parse_args()

    glossary = json.loads(args.glossary_json) if args.glossary_json else None
    engine = HunyuanMTTranslator(args.model)
    print(
        engine.translate(
            args.text,
            target_language=args.tgt,
            glossary=glossary,
            context=args.context,
            preserve_format_tags=args.preserve_tags,
        )
    )


if __name__ == "__main__":
    main()
```

## `19_browser_extension_mv3/background.js`
```javascript
const DEFAULT_CFG = {
  endpoint: "http://localhost:8080/translate",
  engine: "argos",
  source: "en",
  target: "pt",
  bilingual: true,
};

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "os-ai-translate-selection",
    title: "Traduzir seleção com IA Open-Source Local",
    contexts: ["selection"],
  });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId === "os-ai-translate-selection" && tab && tab.id) {
    chrome.tabs.sendMessage(tab.id, { action: "translate_selection", text: info.selectionText });
  }
});

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg.action === "call_local_translator") {
    chrome.storage.local.get(DEFAULT_CFG, async (cfg) => {
      try {
        const res = await fetch(cfg.endpoint, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            q: msg.text,
            source: cfg.source,
            target: cfg.target,
            engine: cfg.engine,
            format: "text",
          }),
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        sendResponse({ ok: true, translatedText: data.translatedText });
      } catch (err) {
        sendResponse({ ok: false, error: err.message });
      }
    });
    return true;
  }
});
```

## `19_browser_extension_mv3/content_script.js`
```javascript
const SKIP_TAGS = new Set(["SCRIPT", "STYLE", "CODE", "PRE", "NOSCRIPT", "TEXTAREA", "INPUT", "SVG"]);
const TRANSLATED_ATTR = "data-os-ai-translated";
let activeObserver = null;

function translateViaBackground(text) {
  return new Promise((resolve, reject) => {
    chrome.runtime.sendMessage({ action: "call_local_translator", text }, (resp) => {
      if (chrome.runtime.lastError) return reject(new Error(chrome.runtime.lastError.message));
      if (!resp || !resp.ok) return reject(new Error(resp ? resp.error : "Sem resposta do serviço"));
      resolve(resp.translatedText);
    });
  });
}

function collectTranslatableBlocks(root = document.body) {
  const candidates = root.querySelectorAll("p, h1, h2, h3, h4, li, blockquote, figcaption, td, th");
  return Array.from(candidates).filter((el) => {
    if (SKIP_TAGS.has(el.tagName)) return false;
    if (el.getAttribute(TRANSLATED_ATTR) === "1") return false;
    const txt = (el.innerText || "").trim();
    return txt.length >= 6 && txt.length <= 1800;
  });
}

async function translatePage(bilingual = true) {
  const blocks = collectTranslatableBlocks();
  for (const el of blocks) {
    el.setAttribute(TRANSLATED_ATTR, "1");
    const original = el.innerText.trim();
    try {
      const translated = await translateViaBackground(original);
      if (bilingual) {
        const span = document.createElement("div");
        span.className = "os-ai-bilingual-block";
        span.style.cssText =
          "margin-top:4px;padding:4px 8px;border-left:3px solid #38bdf8;background:rgba(56,189,248,0.1);font-size:0.95em;";
        span.textContent = translated;
        el.appendChild(span);
      } else {
        el.setAttribute("data-os-ai-original", original);
        el.textContent = translated;
      }
    } catch (err) {
      console.warn("[OS-AI-Translator] Falha ao traduzir bloco:", err.message);
    }
  }
}

function undoTranslations() {
  if (activeObserver) {
    activeObserver.disconnect();
    activeObserver = null;
  }
  document.querySelectorAll(".os-ai-bilingual-block").forEach((n) => n.remove());
  document.querySelectorAll(`[${TRANSLATED_ATTR}="1"]`).forEach((el) => {
    const orig = el.getAttribute("data-os-ai-original");
    if (orig !== null) {
      el.textContent = orig;
      el.removeAttribute("data-os-ai-original");
    }
    el.removeAttribute(TRANSLATED_ATTR);
  });
}

function showFloatingToast(text) {
  const existing = document.getElementById("os-ai-toast");
  if (existing) existing.remove();
  const box = document.createElement("div");
  box.id = "os-ai-toast";
  box.style.cssText =
    "position:fixed;bottom:20px;right:20px;max-width:420px;z-index:2147483647;background:#0f172a;color:#f8fafc;border:1px solid #38bdf8;border-radius:10px;padding:12px 14px;box-shadow:0 8px 24px rgba(0,0,0,0.45);font:14px/1.45 system-ui,sans-serif;";
  box.textContent = text;
  box.onclick = () => box.remove();
  document.body.appendChild(box);
}

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg.action === "translate_page") {
    translatePage(Boolean(msg.bilingual)).then(() => {
      if (msg.watchDynamic && !activeObserver) {
        activeObserver = new MutationObserver(() => translatePage(Boolean(msg.bilingual)));
        activeObserver.observe(document.body, { childList: true, subtree: true });
      }
      sendResponse({ ok: true });
    });
    return true;
  }
  if (msg.action === "undo_page") {
    undoTranslations();
    sendResponse({ ok: true });
  }
  if (msg.action === "translate_selection") {
    translateViaBackground(msg.text)
      .then((res) => showFloatingToast(res))
      .catch((err) => showFloatingToast("Erro na tradução local: " + err.message));
  }
});
```

## `19_browser_extension_mv3/manifest.json`
```json
{
  "manifest_version": 3,
  "name": "Open-Source AI Local Translator",
  "version": "3.0.0",
  "description": "Tradução bilíngue ou direta de páginas inteiras e textos selecionados usando APIs open-source locais (FastAPI, LibreTranslate, LTEngine ou Ollama).",
  "permissions": [
    "activeTab",
    "scripting",
    "storage",
    "contextMenus"
  ],
  "host_permissions": [
    "http://localhost/*",
    "http://127.0.0.1/*",
    "<all_urls>"
  ],
  "background": {
    "service_worker": "background.js"
  },
  "action": {
    "default_popup": "popup.html",
    "default_title": "Open-Source AI Translator"
  },
  "content_scripts": [
    {
      "matches": [
        "<all_urls>"
      ],
      "js": [
        "content_script.js"
      ],
      "run_at": "document_idle"
    }
  ]
}
```

## `19_browser_extension_mv3/popup.html`
```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <style>
    body { width: 310px; margin: 0; padding: 14px; background: #0f172a; color: #f8fafc; font-family: system-ui, sans-serif; font-size: 13px; }
    h1 { font-size: 15px; margin: 0 0 10px 0; }
    label { display: block; margin-bottom: 8px; }
    input[type="text"], select { width: 100%; margin-top: 3px; padding: 6px; border-radius: 6px; border: 1px solid #334155; background: #1e293b; color: #f8fafc; box-sizing: border-box; }
    .row { display: flex; gap: 8px; margin-top: 10px; }
    button { flex: 1; padding: 8px; border: none; border-radius: 6px; font-weight: 700; cursor: pointer; background: #38bdf8; color: #082f49; }
    button.sec { background: #334155; color: #f8fafc; }
    #msg { margin-top: 8px; color: #94a3b8; font-size: 12px; }
  </style>
</head>
<body>
  <h1>IA Open-Source Translator</h1>
  <label>Endpoint Local:<input id="endpoint" type="text" value="http://localhost:8080/translate" /></label>
  <label>Motor:
    <select id="engine">
      <option value="argos">Argos Translate (CPU Offline)</option>
      <option value="nllb">Meta NLLB-200</option>
      <option value="opus">OPUS-MT / Marian</option>
      <option value="ollama">Ollama LLM Local</option>
      <option value="hunyuan_mt">Tencent HY-MT1.5</option>
    </select>
  </label>
  <div class="row">
    <label style="flex:1;">Origem:<input id="source" type="text" value="en" /></label>
    <label style="flex:1;">Destino:<input id="target" type="text" value="pt" /></label>
  </div>
  <label><input id="bilingual" type="checkbox" checked /> Modo bilíngue (manter original)</label>
  <label><input id="watchDynamic" type="checkbox" /> Observar conteúdo dinâmico (SPA)</label>
  <div class="row">
    <button id="translatePageBtn">Traduzir Página</button>
    <button id="undoBtn" class="sec">Restaurar</button>
  </div>
  <div id="msg">Configure sua API local e clique em Traduzir.</div>
  <script src="popup.js"></script>
</body>
</html>
```

## `19_browser_extension_mv3/popup.js`
```javascript
const fields = ["endpoint", "engine", "source", "target", "bilingual", "watchDynamic"];
const msgEl = document.getElementById("msg");

chrome.storage.local.get(
  { endpoint: "http://localhost:8080/translate", engine: "argos", source: "en", target: "pt", bilingual: true, watchDynamic: false },
  (cfg) => {
    fields.forEach((id) => {
      const el = document.getElementById(id);
      if (el.type === "checkbox") el.checked = Boolean(cfg[id]);
      else el.value = cfg[id];
    });
  }
);

function saveConfig() {
  const cfg = {};
  fields.forEach((id) => {
    const el = document.getElementById(id);
    cfg[id] = el.type === "checkbox" ? el.checked : el.value.trim();
  });
  chrome.storage.local.set(cfg);
  return cfg;
}

document.getElementById("translatePageBtn").addEventListener("click", async () => {
  const cfg = saveConfig();
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  msgEl.textContent = "Traduzindo blocos visíveis...";
  chrome.tabs.sendMessage(tab.id, { action: "translate_page", bilingual: cfg.bilingual, watchDynamic: cfg.watchDynamic }, () => {
    msgEl.textContent = "Tradução concluída.";
  });
});

document.getElementById("undoBtn").addEventListener("click", async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  chrome.tabs.sendMessage(tab.id, { action: "undo_page" }, () => {
    msgEl.textContent = "Página restaurada ao original.";
  });
});
```

## `20_document_markdown_html_epub_translator/doc_structure_translator.py`
````python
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
````

## `21_agentic_multi_pass_translator/agentic_translation_pipeline.py`
```python
"""
Pipeline Multiagente de Tradução de Alta Precisão (3 Passes):
  Agente 1 (Tradutor): gera tradução inicial fiel.
  Agente 2 (Crítico MQM): audita omissões, falsos cognatos e cumprimento de glossário.
  Agente 3 (Editor Final): aplica as correções da crítica e entrega versão final polida.
"""

import argparse
import json
from typing import Dict, Optional
import httpx


class AgenticTranslationWorkflow:
    def __init__(
        self,
        backend: str = "ollama",
        base_url: str = "http://localhost:11434",
        model: str = "gemma3:4b",
        timeout: float = 120.0,
    ):
        self.backend = backend
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def _call_llm(self, prompt: str, temperature: float = 0.15) -> str:
        with httpx.Client(timeout=self.timeout) as client:
            if self.backend == "ollama":
                r = client.post(
                    f"{self.base_url}/api/generate",
                    json={"model": self.model, "prompt": prompt, "stream": False, "options": {"temperature": temperature}},
                )
                r.raise_for_status()
                return r.json()["response"].strip()
            r = client.post(
                f"{self.base_url}/v1/chat/completions",
                json={"model": self.model, "temperature": temperature, "messages": [{"role": "user", "content": prompt}]},
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"].strip()

    def run(
        self,
        text: str,
        src_lang: str = "Inglês",
        tgt_lang: str = "Português do Brasil",
        domain: str = "geral",
        glossary: Optional[Dict[str, str]] = None,
    ) -> Dict[str, str]:
        glossary_str = (
            "\n".join(f"- {k} => {v}" for k, v in glossary.items()) if glossary else "(nenhum glossário obrigatório)"
        )

        draft_prompt = (
            f"Atue como Tradutor Sênior especialista em domínio '{domain}' ({src_lang} -> {tgt_lang}).\n"
            f"Glossário obrigatório:\n{glossary_str}\n\n"
            f"Retorne APENAS a tradução inicial do texto abaixo:\n{text}"
        )
        draft = self._call_llm(draft_prompt, temperature=0.1)

        critic_prompt = (
            f"Atue como Revisor MQM de tradução ({src_lang} -> {tgt_lang}).\n"
            f"Glossário obrigatório:\n{glossary_str}\n\n"
            f"Original:\n{text}\n\n"
            f"Rascunho traduzido:\n{draft}\n\n"
            "Liste objetivamente em tópicos curtos: (1) erros de sentido/omissões, "
            "(2) violações de glossário, (3) trechos pouco naturais. Se estiver excelente, diga 'SEM_ERROS'."
        )
        critique = self._call_llm(critic_prompt, temperature=0.1)

        if "SEM_ERROS" in critique.upper():
            final_text = draft
        else:
            editor_prompt = (
                f"Atue como Editor Final em {tgt_lang}. Melhore o rascunho aplicando a crítica abaixo.\n"
                f"Original:\n{text}\n\n"
                f"Rascunho:\n{draft}\n\n"
                f"Crítica:\n{critique}\n\n"
                "Retorne APENAS a versão final revisada, sem comentários extras."
            )
            final_text = self._call_llm(editor_prompt, temperature=0.2)

        return {
            "draft_translation": draft,
            "quality_critique": critique,
            "final_translation": final_text,
        }


def main():
    parser = argparse.ArgumentParser(description="Pipeline Multiagente de Tradução (3 Passes)")
    parser.add_argument("--backend", choices=["ollama", "openai_compat"], default="ollama")
    parser.add_argument("--url", default="http://localhost:11434")
    parser.add_argument("--model", default="gemma3:4b")
    parser.add_argument("--src", default="Inglês")
    parser.add_argument("--tgt", default="Português do Brasil")
    parser.add_argument("--domain", default="técnico/literário")
    parser.add_argument("--glossary-json", default=None)
    parser.add_argument("--text", required=True)
    args = parser.parse_args()

    glossary = json.loads(args.glossary_json) if args.glossary_json else None
    wf = AgenticTranslationWorkflow(args.backend, args.url, args.model)
    print(json.dumps(wf.run(args.text, args.src, args.tgt, args.domain, glossary), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
```

## `22_tokenizer_and_export_pipeline/train_spm_and_export.py`
```python
"""
Pipeline de Tokenização e Exportação para Produção:
  1) Treina um tokenizador subword Google SentencePiece (Unigram ou BPE) compartilhado (.model/.vocab)
  2) Exporta checkpoints Seq2Seq treinados (NLLB/Marian/M2M100) para CTranslate2 INT8 (CPU rápida)
  3) Exporta checkpoints Hugging Face para ONNX (compatível com Transformers.js no navegador)
"""

import argparse
import subprocess
from pathlib import Path
from typing import List


def train_sentencepiece(
    input_files: List[str],
    model_prefix: str = "./run_spm/spm_shared",
    vocab_size: int = 32000,
    model_type: str = "unigram",
    character_coverage: float = 0.9995,
) -> Path:
    import sentencepiece as spm

    out_prefix = Path(model_prefix)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    spm.SentencePieceTrainer.train(
        input=",".join(input_files),
        model_prefix=str(out_prefix),
        vocab_size=vocab_size,
        model_type=model_type,
        character_coverage=character_coverage,
        pad_id=0,
        unk_id=1,
        bos_id=2,
        eos_id=3,
    )
    model_path = Path(f"{out_prefix}.model")
    print(f"[SentencePiece] Tokenizador treinado e salvo em: {model_path}")
    return model_path


def export_to_ctranslate2(model_path: str, output_dir: str, quantization: str = "int8") -> None:
    cmd = [
        "ct2-transformers-converter",
        "--model", model_path,
        "--output_dir", output_dir,
        "--quantization", quantization,
        "--force",
    ]
    print("[Export-CT2] Executando:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def export_to_onnx_browser(model_path: str, output_dir: str) -> None:
    cmd = [
        "optimum-cli",
        "export",
        "onnx",
        "--model", model_path,
        "--task", "text2text-generation-with-past",
        output_dir,
    ]
    print("[Export-ONNX] Executando:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    parser = argparse.ArgumentParser(description="SentencePiece Trainer + Exportador CT2/ONNX")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_spm = sub.add_parser("train-spm", help="Treina tokenizador SentencePiece")
    p_spm.add_argument("--inputs", nargs="+", required=True)
    p_spm.add_argument("--prefix", default="./run_spm/spm_shared")
    p_spm.add_argument("--vocab-size", type=int, default=32000)
    p_spm.add_argument("--model-type", choices=["unigram", "bpe"], default="unigram")

    p_ct2 = sub.add_parser("export-ct2", help="Exporta modelo HF para CTranslate2 INT8")
    p_ct2.add_argument("--model", required=True)
    p_ct2.add_argument("--output-dir", required=True)
    p_ct2.add_argument("--quantization", default="int8")

    p_onnx = sub.add_parser("export-onnx", help="Exporta modelo HF para ONNX (Navegador/Transformers.js)")
    p_onnx.add_argument("--model", required=True)
    p_onnx.add_argument("--output-dir", required=True)

    args = parser.parse_args()
    if args.cmd == "train-spm":
        train_sentencepiece(args.inputs, args.prefix, args.vocab_size, args.model_type)
    elif args.cmd == "export-ct2":
        export_to_ctranslate2(args.model, args.output_dir, args.quantization)
    elif args.cmd == "export-onnx":
        export_to_onnx_browser(args.model, args.output_dir)


if __name__ == "__main__":
    main()
```

## `23_translategemma_and_seedx/translategemma_seedx_translator.py`
```python
"""
Tradutores Especializados de Nova Geração Open-Source (2025/2026):
  1) Google TranslateGemma (4B / 12B / 27B) via Ollama ou Hugging Face
     - Aplica Smart Chunking seguro (<=100 palavras/bloco) para evitar truncamento em textos longos.
  2) ByteDance Seed-X-7B (Instruct / PPO) via Hugging Face ou vLLM
     - Usa prompt bruto direto SEM apply_chat_template, conforme especificação oficial do repositório.
Repositórios oficiais:
  - https://github.com/neosun100/translategemma
  - https://github.com/ByteDance-Seed/Seed-X-7B
"""

import argparse
import re
from typing import List, Optional


def smart_word_chunks(text: str, max_words: int = 100) -> List[str]:
    """Divide textos longos em blocos seguros (<=100 palavras) respeitando limites de frases e parágrafos."""
    paragraphs = text.split("\n")
    chunks: List[str] = []
    for para in paragraphs:
        stripped = para.strip()
        if not stripped:
            chunks.append("")
            continue
        words = stripped.split()
        if len(words) <= max_words:
            chunks.append(stripped)
            continue

        sentences = re.split(r"(?<=[.!?。！？])\s+", stripped)
        buf: List[str] = []
        buf_words = 0
        for sent in sentences:
            w_count = len(sent.split())
            if buf and buf_words + w_count > max_words:
                chunks.append(" ".join(buf))
                buf = [sent]
                buf_words = w_count
            elif w_count > max_words:
                if buf:
                    chunks.append(" ".join(buf))
                    buf, buf_words = [], 0
                sent_words = sent.split()
                for i in range(0, len(sent_words), max_words):
                    chunks.append(" ".join(sent_words[i : i + max_words]))
            else:
                buf.append(sent)
                buf_words += w_count
        if buf:
            chunks.append(" ".join(buf))
    return chunks


class TranslateGemmaClient:
    """Cliente local para TranslateGemma (via Ollama: translategemma:4b / 12b / 27b)."""

    def __init__(
        self,
        model: str = "translategemma:4b",
        base_url: str = "http://localhost:11434",
        chunk_words: int = 100,
        timeout: float = 120.0,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.chunk_words = chunk_words
        self.timeout = timeout

    @staticmethod
    def build_prompt(chunk: str, src_lang: str, tgt_lang: str, prev_context: Optional[str] = None) -> str:
        ctx = f"Previous context (for consistency only, do not translate):\n{prev_context}\n\n" if prev_context else ""
        return (
            f"{ctx}"
            f"Translate the following text from {src_lang} to {tgt_lang}. "
            f"Output ONLY the translation.\n\n{chunk}"
        )

    def translate_text(self, text: str, src_lang: str = "English", tgt_lang: str = "Portuguese") -> str:
        chunks = smart_word_chunks(text, max_words=self.chunk_words)
        translated_parts: List[str] = []
        prev_ctx: Optional[str] = None

        import httpx
        with httpx.Client(timeout=self.timeout) as client:
            for chunk in chunks:
                if not chunk.strip():
                    translated_parts.append("")
                    continue
                prompt = self.build_prompt(chunk, src_lang, tgt_lang, prev_ctx)
                resp = client.post(
                    f"{self.base_url}/api/generate",
                    json={"model": self.model, "prompt": prompt, "stream": False, "options": {"temperature": 0.1}},
                )
                resp.raise_for_status()
                out = resp.json()["response"].strip()
                translated_parts.append(out)
                prev_ctx = chunk[-200:]
        return "\n".join(translated_parts)


class SeedX7BTranslator:
    """
    Cliente para ByteDance Seed-X-7B-PPO / Instruct.
    IMPORTANTE: Seed-X não utiliza chat template; envia prompt direto especializado.
    """

    LANG_TAG_MAP = {
        "pt": "pt",
        "en": "en",
        "es": "es",
        "fr": "fr",
        "de": "de",
        "ja": "ja",
        "ko": "ko",
        "zh": "zh",
        "ru": "ru",
        "ar": "ar",
        "it": "it",
    }

    def __init__(self, model_name: str = "ByteDance-Seed/Seed-X-PPO-7B", load_in_4bit: bool = False):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._torch = torch
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        kwargs = {"device_map": "auto"} if self.device == "cuda" else {}
        if load_in_4bit and self.device == "cuda":
            from transformers import BitsAndBytesConfig
            kwargs["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True)
        else:
            kwargs["torch_dtype"] = torch.float16 if self.device == "cuda" else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(model_name, **kwargs)
        self.model.eval()

    @classmethod
    def build_raw_prompt(cls, text: str, tgt_lang: str = "pt") -> str:
        tag = cls.LANG_TAG_MAP.get(tgt_lang.lower(), tgt_lang.lower())
        return f"Translate the following sentence into {tag}:\n{text} <{tag}>"

    def translate(self, text: str, tgt_lang: str = "pt", max_new_tokens: int = 512) -> str:
        prompt = self.build_raw_prompt(text, tgt_lang)
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        with self._torch.inference_mode():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                num_beams=4,
                do_sample=False,
            )
        decoded = self.tokenizer.decode(outputs[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True)
        return decoded.strip()


def main():
    parser = argparse.ArgumentParser(description="TranslateGemma & ByteDance Seed-X-7B")
    parser.add_argument("--family", choices=["translategemma", "seedx"], default="translategemma")
    parser.add_argument("--model", default=None)
    parser.add_argument("--src", default="English")
    parser.add_argument("--tgt", default="Portuguese")
    parser.add_argument("--text", required=True)
    args = parser.parse_args()

    if args.family == "translategemma":
        client = TranslateGemmaClient(model=args.model or "translategemma:4b")
        print(client.translate_text(args.text, args.src, args.tgt))
    else:
        engine = SeedX7BTranslator(model_name=args.model or "ByteDance-Seed/Seed-X-PPO-7B")
        print(engine.translate(args.text, tgt_lang=args.tgt))


if __name__ == "__main__":
    main()
```

## `24_realtime_audio_whisper_simul/realtime_speech_translator.py`
```python
"""
Pipeline Open-Source de Transcrição + Tradução Simultânea / Áudio para Legendas (.SRT/.VTT):
  - Motor ASR: SYSTRAN faster-whisper (CTranslate2 INT8/FP16 com filtro VAD)
  - Cascata de tradução: Argos Offline, NLLB-200 ou Ollama/TranslateGemma
  - Modo SimulStreaming: política incremental de confirmação por prefixo estável (LocalAgreement)
Repositórios de referência:
  - https://github.com/SYSTRAN/faster-whisper
  - https://github.com/ufal/SimulStreaming
"""

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List


@dataclass
class TimedSegment:
    start_sec: float
    end_sec: float
    source_text: str
    translated_text: str = ""


def format_timestamp(seconds: float, vtt: bool = False) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(ms_total, 3600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    sep = "." if vtt else ","
    return f"{hours:02d}:{minutes:02d}:{secs:02d}{sep}{ms:03d}"


class LocalAgreementBuffer:
    """
    Política inspirada no WhisperStreaming / SimulStreaming:
    Confirma apenas o maior prefixo de palavras idêntico entre duas hipóteses consecutivas,
    reduzindo cintilação em legendas ao vivo.
    """

    def __init__(self) -> None:
        self.confirmed_words: List[str] = []
        self.prev_hypothesis: List[str] = []

    def update(self, new_hypothesis_text: str) -> str:
        new_words = new_hypothesis_text.strip().split()
        common: List[str] = []
        for a, b in zip(self.prev_hypothesis, new_words):
            if a == b:
                common.append(a)
            else:
                break
        self.prev_hypothesis = new_words

        if len(common) > len(self.confirmed_words):
            newly_committed = common[len(self.confirmed_words) :]
            self.confirmed_words = common
            return " ".join(newly_committed)
        return ""

    def flush(self) -> str:
        if len(self.prev_hypothesis) > len(self.confirmed_words):
            rem = self.prev_hypothesis[len(self.confirmed_words) :]
            self.confirmed_words = list(self.prev_hypothesis)
            return " ".join(rem)
        return ""


def export_segments_to_subtitles(
    segments: List[TimedSegment], output_path: Path, as_vtt: bool = False, bilingual: bool = False
) -> None:
    blocks: List[str] = ["WEBVTT"] if as_vtt else []
    for idx, seg in enumerate(segments, start=1):
        t0 = format_timestamp(seg.start_sec, vtt=as_vtt)
        t1 = format_timestamp(seg.end_sec, vtt=as_vtt)
        text = f"{seg.translated_text}\n{seg.source_text}" if (bilingual and seg.translated_text) else (
            seg.translated_text or seg.source_text
        )
        blocks.append(f"{t0} --> {t1}\n{text}" if as_vtt else f"{idx}\n{t0} --> {t1}\n{text}")
    output_path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


def transcribe_and_translate_media(
    media_path: str,
    output_subtitle: str,
    whisper_model: str = "medium",
    device: str = "auto",
    compute_type: str = "int8",
    translate_fn: Callable[[str], str] | None = None,
    bilingual: bool = False,
) -> List[TimedSegment]:
    from faster_whisper import WhisperModel

    model = WhisperModel(whisper_model, device=device, compute_type=compute_type)
    raw_segments, info = model.transcribe(media_path, vad_filter=True, beam_size=5)
    print(f"[Faster-Whisper] Idioma detectado: {info.language} (prob={info.language_probability:.2f})")

    results: List[TimedSegment] = []
    for s in raw_segments:
        src = s.text.strip()
        tr = translate_fn(src) if (translate_fn and src) else src
        results.append(TimedSegment(start_sec=s.start, end_sec=s.end, source_text=src, translated_text=tr))

    out_path = Path(output_subtitle)
    export_segments_to_subtitles(results, out_path, as_vtt=out_path.suffix.lower() == ".vtt", bilingual=bilingual)
    print(f"[SpeechTranslator] {len(results)} segmentos salvos em {out_path}")
    return results


def main():
    parser = argparse.ArgumentParser(description="Faster-Whisper + Tradutor de Legendas ao Vivo / Arquivo")
    parser.add_argument("--input-media", required=True, help="Arquivo .mp4, .mkv, .mp3 ou .wav")
    parser.add_argument("--output-sub", required=True, help="Saída .srt ou .vtt")
    parser.add_argument("--whisper-model", default="small")
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--bilingual", action="store_true")
    args = parser.parse_args()

    import sys
    sys.path.append(str(Path(__file__).resolve().parents[1] / "02_argos_offline"))
    from argos_offline_translator import translate_offline

    transcribe_and_translate_media(
        args.input_media,
        args.output_sub,
        whisper_model=args.whisper_model,
        translate_fn=lambda t: translate_offline(t, args.src, args.tgt),
        bilingual=args.bilingual,
    )


if __name__ == "__main__":
    main()
```

## `25_adaptive_tm_and_pdf_ocr/adaptive_tm_pdf_ocr.py`
```python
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
```

## `README.md`
````markdown
# Open-Source AI Translation, Browser Extension & Training Suite v4.0

Suíte completa e validada com **46 projetos open-source catalogados**, **motores de tradução offline/GPU/navegador**, **Extensão de Navegador Manifest V3 pronta**, **tradutor estrutural de Markdown/HTML/JSON/EPUB**, **pipeline multiagente**, **treinamento Seq2Seq + LoRA/QLoRA + SentencePiece**, **curadoria de corpus** e **avaliação científica**.

## Estrutura de Pastas (v4.0 — 42 arquivos (41 códigos/configs + Compêndio Markdown único))
```text
open_source_translation_ais/
├── README.md
├── requirements.txt
├── docker-compose.yml
├── catalog/
│   ├── ai_translation_training_catalog.json   # 46 projetos open-source estruturados
│   ├── catalog_explorer.py                    # CLI com busca, filtros, stats, CSV/Markdown
│   └── dashboard.html                         # Painel visual offline no navegador
├── 01_nllb_200_meta/nllb_translator.py
├── 02_argos_offline/argos_offline_translator.py
├── 03_opus_mt_marian/opus_mt_translator.py
├── 04_ctranslate2_fast/ct2_fast_engine.py
├── 05_seamless_m4t_multimodal/seamless_multimodal.py
├── 06_local_llm_translator/ollama_ltengine_client.py
├── 07_subtitle_srt_vtt_translator/subtitle_ai_translator.py
├── 08_browser_web_translator/
│   ├── index.html
│   └── translator_app.js
├── 09_unified_fastapi_server/api_server.py
├── 10_madlad400_and_m2m100/madlad_m2m_translator.py
├── 11_training_nllb_marian_finetune/train_seq2seq_mt.py
├── 12_training_llm_lora_qlora/train_llm_translation_lora.py
├── 13_dataset_cleaner_and_builder/prepare_parallel_corpus.py
├── 14_evaluation_bleu_chrf_comet/evaluate_translations.py
├── 15_training_configs_opennmt_marian/
│   ├── opennmt_transformer.yaml
│   ├── marian_train_config.yml
│   ├── opusfilter_config.yaml
│   ├── llama_factory_hunyuan_mt.yaml
│   └── sample_parallel_en_pt.jsonl
├── 16_github_cloner_script/
│   ├── clone_all_repos.sh                     # Clona 44 repositórios oficiais (Linux/macOS)
│   └── clone_all_repos.ps1                    # Clona 44 repositórios oficiais (Windows)
├── 17_tests/test_suite_validation.py          # 11 testes automatizados da suíte inteira
├── 18_hunyuan_mt_and_glossary/
│   └── hunyuan_mt_translator.py               # Tencent HY-MT1.5 (1.8B/7B) + glossário/tags
├── 19_browser_extension_mv3/                  # Extensão Chrome/Edge/Firefox completa (MV3)
│   ├── manifest.json
│   ├── background.js
│   ├── content_script.js
│   ├── popup.html
│   └── popup.js
├── 20_document_markdown_html_epub_translator/
│   └── doc_structure_translator.py            # Traduz .md, .html, .json (i18n) e .epub
├── 21_agentic_multi_pass_translator/
│   └── agentic_translation_pipeline.py        # Pipeline 3 agentes (Tradutor -> Crítico -> Editor)
├── 22_tokenizer_and_export_pipeline/
│   └── train_spm_and_export.py                # Treino SentencePiece + Export CTranslate2/ONNX
├── 23_translategemma_and_seedx/
│   └── translategemma_seedx_translator.py     # Google TranslateGemma + ByteDance Seed-X-7B
├── 24_realtime_audio_whisper_simul/
│   └── realtime_speech_translator.py          # Faster-Whisper + SimulStreaming (.SRT/.VTT)
├── 25_adaptive_tm_and_pdf_ocr/
│   └── adaptive_tm_pdf_ocr.py                 # Memória Adaptativa SQLite WAL + PDF Bilíngue
└── COMPENDIO_COMPLETO_V4.md                   # Todos os 41 códigos reunidos em um único Markdown
```

## Início Rápido
```bash
python -m venv venv
# Linux/macOS: source venv/bin/activate
# Windows:     venv\Scripts\activate
pip install -r requirements.txt
```

## Principais Comandos
* **Abrir Catálogo Visual no Navegador**: abra `catalog/dashboard.html` diretamente no navegador.
* **Explorar Catálogo via CLI**:
  ```bash
  python catalog/catalog_explorer.py --stats
  python catalog/catalog_explorer.py --category navegador_e_extensoes --markdown
  ```
* **Iniciar API REST Unificada (FastAPI)**:
  ```bash
  uvicorn api_server:app --app-dir 09_unified_fastapi_server --host 0.0.0.0 --port 8080 --reload
  ```
* **Instalar a Extensão de Navegador (`19_browser_extension_mv3/`)**:
  No Chrome/Edge acesse `chrome://extensions`, ative *Modo do desenvolvedor*, clique em *Carregar sem compactação* e selecione a pasta `19_browser_extension_mv3/`.
* **Validar Toda a Suíte**:
  ```bash
  python 17_tests/test_suite_validation.py
  ```

## Novos Módulos Adicionados na v4.0
* `23_translategemma_and_seedx/translategemma_seedx_translator.py` — Google TranslateGemma (chunking seguro `chunk_size=100`) + ByteDance Seed-X-7B (raw prompt sem chat template).
* `24_realtime_audio_whisper_simul/realtime_speech_translator.py` — SYSTRAN Faster-Whisper + política incremental LocalAgreement (SimulStreaming) + exportação `.srt`/`.vtt` bilíngue.
* `25_adaptive_tm_and_pdf_ocr/adaptive_tm_pdf_ocr.py` — Memória de Tradução Adaptativa SQLite WAL (inspirada no ModernMT) com fuzzy match + tradutor bilíngue de PDFs.
````

## `catalog/ai_translation_training_catalog.json`
```json
{
  "catalog_name": "Catálogo Completo Open-Source de IAs de Tradução, Voz Tempo Real, Navegador, OCR e Treinamento",
  "version": "4.0.0",
  "categories": [
    "inferencia_offline",
    "modelos_multilingues_nmt",
    "llms_traducao",
    "treinamento_frameworks",
    "curadoria_dados_corpus",
    "avaliacao_metricas",
    "navegador_e_extensoes",
    "multimodal_midia_documentos",
    "voz_tempo_real_asr"
  ],
  "projects": [
    {
      "id": "argos-translate",
      "name": "Argos Translate",
      "category": "inferencia_offline",
      "github": "https://github.com/argosopentech/argos-translate",
      "license": "MIT",
      "stack": [
        "Python",
        "CTranslate2",
        "SentencePiece"
      ],
      "hardware": "CPU (leve) ou GPU",
      "supports_training": false,
      "summary": "Tradução neural 100% offline com pacotes .argosmodel; motor base do LibreTranslate."
    },
    {
      "id": "libretranslate",
      "name": "LibreTranslate",
      "category": "inferencia_offline",
      "github": "https://github.com/LibreTranslate/LibreTranslate",
      "license": "AGPL-3.0",
      "stack": [
        "Python",
        "Flask",
        "Argos Translate"
      ],
      "hardware": "CPU ou GPU",
      "supports_training": false,
      "summary": "Servidor API REST e interface Web auto-hospedável de tradução open-source."
    },
    {
      "id": "ltengine",
      "name": "LibreTranslate LTEngine",
      "category": "llms_traducao",
      "github": "https://github.com/LibreTranslate/LTEngine",
      "license": "AGPL-3.0",
      "stack": [
        "Rust",
        "llama.cpp"
      ],
      "hardware": "CPU / GPU (GGUF)",
      "supports_training": false,
      "summary": "Motor em Rust + llama.cpp para tradução via LLMs GGUF locais compatível com a API LibreTranslate."
    },
    {
      "id": "ctranslate2",
      "name": "OpenNMT CTranslate2",
      "category": "inferencia_offline",
      "github": "https://github.com/OpenNMT/CTranslate2",
      "license": "MIT",
      "stack": [
        "C++",
        "Python",
        "CUDA",
        "AVX2"
      ],
      "hardware": "CPU INT8 / GPU FP16",
      "supports_training": false,
      "summary": "Motor C++ de inferência ultrarrápida com quantização INT8/FP16 para NLLB, Marian, OpenNMT e Whisper."
    },
    {
      "id": "nllb-200",
      "name": "Meta NLLB-200 (Fairseq)",
      "category": "modelos_multilingues_nmt",
      "github": "https://github.com/facebookresearch/fairseq",
      "huggingface": "facebook/nllb-200-distilled-600M",
      "license": "CC-BY-NC-4.0 / MIT (código)",
      "stack": [
        "Python",
        "PyTorch",
        "Transformers"
      ],
      "hardware": "CPU (600M) / GPU (1.3B, 3.3B, 54B MoE)",
      "supports_training": true,
      "summary": "Tradução neural direta entre 200 idiomas, incluindo idiomas de baixos recursos."
    },
    {
      "id": "madlad-400",
      "name": "Google MADLAD-400",
      "category": "modelos_multilingues_nmt",
      "github": "https://github.com/google-research/google-research",
      "huggingface": "google/madlad400-3b-mt",
      "license": "Apache-2.0",
      "stack": [
        "Python",
        "PyTorch",
        "T5/Transformers"
      ],
      "hardware": "GPU (3B / 7B / 10B)",
      "supports_training": true,
      "summary": "Família de modelos T5 multilíngues cobrindo mais de 400 idiomas com excelente desempenho em pares raros."
    },
    {
      "id": "m2m-100",
      "name": "Meta M2M-100",
      "category": "modelos_multilingues_nmt",
      "github": "https://github.com/facebookresearch/fairseq/tree/main/examples/m2m_100",
      "huggingface": "facebook/m2m100_418M",
      "license": "MIT",
      "stack": [
        "Python",
        "PyTorch",
        "Transformers"
      ],
      "hardware": "CPU ou GPU (418M / 1.2B)",
      "supports_training": true,
      "summary": "Primeiro modelo multilíngue many-to-many não centrado em inglês, traduzindo diretamente entre 100 idiomas."
    },
    {
      "id": "opus-mt",
      "name": "Helsinki-NLP OPUS-MT",
      "category": "modelos_multilingues_nmt",
      "github": "https://github.com/Helsinki-NLP/Opus-MT",
      "huggingface": "Helsinki-NLP/opus-mt-tc-big-en-pt",
      "license": "Apache-2.0 / CC-BY-4.0",
      "stack": [
        "Python",
        "MarianNMT",
        "Transformers"
      ],
      "hardware": "CPU muito rápido (~300MB/par)",
      "supports_training": true,
      "summary": "Mais de 1.000 modelos leves e especializados treinados no corpus OPUS."
    },
    {
      "id": "hunyuan-mt",
      "name": "Tencent HY-MT1.5 / Hunyuan-MT",
      "category": "llms_traducao",
      "github": "https://github.com/Tencent-Hunyuan/HY-MT",
      "huggingface": "tencent/HY-MT1.5-1.8B",
      "license": "Tencent Hunyuan Open License",
      "stack": [
        "Python",
        "PyTorch",
        "vLLM",
        "GGUF",
        "LLaMA-Factory"
      ],
      "hardware": "CPU/Edge (1.8B GGUF/INT4) ou GPU (7B FP8/BF16)",
      "supports_training": true,
      "summary": "Modelos especializados de 1.8B e 7B para 33+ idiomas com intervenção terminológica, contexto e preservação de tags."
    },
    {
      "id": "tower-llm",
      "name": "Unbabel TowerLLM / TowerInstruct",
      "category": "llms_traducao",
      "github": "https://github.com/deep-spin/tower-eval",
      "huggingface": "Unbabel/TowerInstruct-7B-v0.2",
      "license": "CC-BY-NC-4.0 / Apache-2.0 (código)",
      "stack": [
        "Python",
        "PyTorch",
        "Transformers",
        "vLLM"
      ],
      "hardware": "GPU 8GB+ (4-bit) / 16GB+ (FP16)",
      "supports_training": true,
      "summary": "LLMs multilíngues especializados em tradução, pós-edição, estimativa de qualidade e glossários."
    },
    {
      "id": "alma-r",
      "name": "ALMA / ALMA-R",
      "category": "llms_traducao",
      "github": "https://github.com/fe1ixxu/ALMA",
      "huggingface": "haoranxu/ALMA-7B-R",
      "license": "MIT",
      "stack": [
        "Python",
        "PyTorch",
        "LoRA",
        "CPO"
      ],
      "hardware": "GPU 8GB+ (4-bit)",
      "supports_training": true,
      "summary": "Paradigma de fine-tuning em dois estágios + CPO (Contrastive Preference Optimization) para LLMs de tradução."
    },
    {
      "id": "agentic-translation-company",
      "name": "Agentic AI Translation Company",
      "category": "llms_traducao",
      "github": "https://github.com/Max-Lee-explore/agentic-ai-translation-company",
      "license": "MIT",
      "stack": [
        "Python",
        "Multi-Agent",
        "LLM"
      ],
      "hardware": "CPU/GPU via LLM local ou API",
      "supports_training": false,
      "summary": "Arquitetura multiagente com papéis de tradutor, revisor terminológico e editor final."
    },
    {
      "id": "eole-opennmt",
      "name": "Eole (Sucessor do OpenNMT-py)",
      "category": "treinamento_frameworks",
      "github": "https://github.com/eole-nlp/eole",
      "license": "MIT",
      "stack": [
        "Python",
        "PyTorch",
        "LoRA",
        "FlashAttention"
      ],
      "hardware": "GPU (1+ GPUs)",
      "supports_training": true,
      "summary": "Framework modular moderno dos criadores do OpenNMT-py para treinar NMT, LLMs e estimadores de qualidade."
    },
    {
      "id": "opennmt-py",
      "name": "OpenNMT-py",
      "category": "treinamento_frameworks",
      "github": "https://github.com/OpenNMT/OpenNMT-py",
      "license": "MIT",
      "stack": [
        "Python",
        "PyTorch"
      ],
      "hardware": "GPU",
      "supports_training": true,
      "summary": "Framework clássico de treinamento Transformer NMT e fine-tuning LoRA/4-bit com exportação direta para CTranslate2."
    },
    {
      "id": "marian-nmt",
      "name": "MarianNMT",
      "category": "treinamento_frameworks",
      "github": "https://github.com/marian-nmt/marian",
      "license": "MIT",
      "stack": [
        "C++",
        "CUDA",
        "Intel MKL"
      ],
      "hardware": "Multi-GPU (treino) / CPU (inferência)",
      "supports_training": true,
      "summary": "Framework C++ de altíssima eficiência usado pela Microsoft, Mozilla (Bergamot) e Helsinki-NLP."
    },
    {
      "id": "fairseq2",
      "name": "Meta fairseq2",
      "category": "treinamento_frameworks",
      "github": "https://github.com/facebookresearch/fairseq2",
      "license": "MIT",
      "stack": [
        "Python",
        "C++",
        "PyTorch"
      ],
      "hardware": "GPU",
      "supports_training": true,
      "summary": "Sucessor moderno do fairseq da Meta para treinar modelos de tradução, fala e linguagem em larga escala."
    },
    {
      "id": "sockeye",
      "name": "AWS Sockeye",
      "category": "treinamento_frameworks",
      "github": "https://github.com/awslabs/sockeye",
      "license": "Apache-2.0",
      "stack": [
        "Python",
        "PyTorch"
      ],
      "hardware": "GPU",
      "supports_training": true,
      "summary": "Framework de produção da Amazon para treinamento e inferência rápida de modelos Sequence-to-Sequence."
    },
    {
      "id": "joeynmt",
      "name": "JoeyNMT",
      "category": "treinamento_frameworks",
      "github": "https://github.com/joeynmt/joeynmt",
      "license": "Apache-2.0",
      "stack": [
        "Python",
        "PyTorch"
      ],
      "hardware": "CPU / GPU (didático e pesquisa)",
      "supports_training": true,
      "summary": "Framework minimalista e altamente legível para aprender e prototipar arquiteturas NMT do zero."
    },
    {
      "id": "opus-mt-train",
      "name": "OPUS-MT-train",
      "category": "treinamento_frameworks",
      "github": "https://github.com/Helsinki-NLP/OPUS-MT-train",
      "license": "MIT",
      "stack": [
        "Makefile",
        "Marian",
        "Python"
      ],
      "hardware": "GPU",
      "supports_training": true,
      "summary": "Receitas completas para baixar dados do OPUS, tokenizar com SentencePiece e treinar modelos multilíngues."
    },
    {
      "id": "mt-finetune-nllb",
      "name": "MT-Finetune-NLLB (DSFSI)",
      "category": "treinamento_frameworks",
      "github": "https://github.com/dsfsi/mt-finetune-nllb",
      "license": "MIT",
      "stack": [
        "Python",
        "Transformers",
        "COMET",
        "SacreBLEU"
      ],
      "hardware": "GPU",
      "supports_training": true,
      "summary": "Pipeline completo para fine-tuning de NLLB-200, incluindo adição de novos tokens de idioma e avaliação automática."
    },
    {
      "id": "finetune-translation-nmt-llm",
      "name": "Finetune Translation (NLLB + Llama)",
      "category": "treinamento_frameworks",
      "github": "https://github.com/barbaroo/finetune_translation",
      "license": "MIT",
      "stack": [
        "Python",
        "YAML",
        "LoRA",
        "NLLB",
        "Llama"
      ],
      "hardware": "GPU",
      "supports_training": true,
      "summary": "Configurações reproduzíveis para fine-tuning comparativo de NLLB-200 e LLMs com dados paralelos e sintéticos."
    },
    {
      "id": "llama-factory",
      "name": "LLaMA-Factory",
      "category": "treinamento_frameworks",
      "github": "https://github.com/hiyouga/LLaMA-Factory",
      "license": "Apache-2.0",
      "stack": [
        "Python",
        "PyTorch",
        "LoRA",
        "QLoRA",
        "DeepSpeed"
      ],
      "hardware": "GPU (1+ GPUs)",
      "supports_training": true,
      "summary": "Suite unificada de fine-tuning (SFT, LoRA, DPO, ORPO) usada oficialmente para treinar modelos como Hunyuan-MT e Qwen."
    },
    {
      "id": "sentencepiece",
      "name": "Google SentencePiece",
      "category": "curadoria_dados_corpus",
      "github": "https://github.com/google/sentencepiece",
      "license": "Apache-2.0",
      "stack": [
        "C++",
        "Python"
      ],
      "hardware": "CPU",
      "supports_training": true,
      "summary": "Tokenizador subword independente de idioma (BPE e Unigram) essencial para treinar modelos NMT do zero."
    },
    {
      "id": "opusfilter",
      "name": "Helsinki-NLP OpusFilter",
      "category": "curadoria_dados_corpus",
      "github": "https://github.com/Helsinki-NLP/OpusFilter",
      "license": "MIT",
      "stack": [
        "Python",
        "YAML",
        "OpusTools"
      ],
      "hardware": "CPU / GPU",
      "supports_training": true,
      "summary": "Toolkit configurável em YAML para filtrar, limpar e combinar corpora paralelos (idioma, alinhamento, embeddings)."
    },
    {
      "id": "bicleaner",
      "name": "Bitextor Bicleaner",
      "category": "curadoria_dados_corpus",
      "github": "https://github.com/bitextor/bicleaner",
      "license": "GPL-3.0",
      "stack": [
        "Python",
        "KenLM"
      ],
      "hardware": "CPU",
      "supports_training": true,
      "summary": "Classificador para detectar e pontuar pares de frases ruidosos ou mal alinhados em corpora paralelos."
    },
    {
      "id": "unbabel-comet",
      "name": "Unbabel COMET & XCOMET",
      "category": "avaliacao_metricas",
      "github": "https://github.com/Unbabel/COMET",
      "license": "Apache-2.0",
      "stack": [
        "Python",
        "PyTorch",
        "XLM-R"
      ],
      "hardware": "CPU / GPU",
      "supports_training": true,
      "summary": "Métrica neural estado da arte para avaliação de tradução com referência (COMET), sem referência (CometKiwi) e XCOMET."
    },
    {
      "id": "sacrebleu",
      "name": "SacreBLEU",
      "category": "avaliacao_metricas",
      "github": "https://github.com/mjpost/sacrebleu",
      "license": "Apache-2.0",
      "stack": [
        "Python"
      ],
      "hardware": "CPU",
      "supports_training": false,
      "summary": "Padrão oficial WMT para métricas reproduzíveis BLEU, chrF, chrF++ e TER com assinatura de versão."
    },
    {
      "id": "mozilla-translations",
      "name": "Mozilla Firefox Translations (Bergamot)",
      "category": "navegador_e_extensoes",
      "github": "https://github.com/mozilla/translations",
      "license": "MPL-2.0",
      "stack": [
        "C++",
        "WebAssembly",
        "JavaScript",
        "Marian"
      ],
      "hardware": "CPU no Navegador (WASM)",
      "supports_training": true,
      "summary": "Pipeline completo de treinamento de modelos destilados + inferência local em WebAssembly no navegador."
    },
    {
      "id": "transformers-js",
      "name": "Hugging Face Transformers.js",
      "category": "navegador_e_extensoes",
      "github": "https://github.com/huggingface/transformers.js",
      "license": "Apache-2.0",
      "stack": [
        "JavaScript",
        "ONNX Runtime Web",
        "WebGPU/WASM"
      ],
      "hardware": "Navegador (WebGPU ou WASM)",
      "supports_training": false,
      "summary": "Executa modelos ONNX quantizados (NLLB-200, OPUS-MT, M2M100) diretamente no navegador sem backend."
    },
    {
      "id": "translate-browser-extension",
      "name": "TRANSLATE! Browser Extension (WASM/WebGPU)",
      "category": "navegador_e_extensoes",
      "github": "https://github.com/MikkoParkkola/translate-browser-extension",
      "license": "MIT",
      "stack": [
        "TypeScript",
        "WebAssembly",
        "WebGPU",
        "Manifest V3"
      ],
      "hardware": "Navegador (Chrome & Firefox)",
      "supports_training": false,
      "summary": "Extensão completa para páginas dinâmicas (MutationObserver) e PDFs com OPUS-MT, TranslateGemma, NLLB-200 e WebMCP."
    },
    {
      "id": "sakutto",
      "name": "Sakutto On-Device LLM Extension",
      "category": "navegador_e_extensoes",
      "github": "https://github.com/jammaru/sakutto",
      "license": "MIT",
      "stack": [
        "TypeScript",
        "wllama",
        "WebGPU",
        "WASM"
      ],
      "hardware": "Navegador (WebGPU / CPU local)",
      "supports_training": false,
      "summary": "Extensão open-source 100% local-first usando PLaMo via wllama para páginas, seleções, legendas de vídeo e PDFs."
    },
    {
      "id": "kiss-translator",
      "name": "KISS Translator",
      "category": "navegador_e_extensoes",
      "github": "https://github.com/fishjar/kiss-translator",
      "license": "GPL-3.0",
      "stack": [
        "JavaScript",
        "Browser Extension",
        "Userscript"
      ],
      "hardware": "Navegador (Chrome / Firefox / Edge / Tampermonkey)",
      "supports_training": false,
      "summary": "Extensão e userscript open-source de tradução bilíngue lado a lado com suporte a APIs locais e customizadas."
    },
    {
      "id": "seamless-m4t",
      "name": "Meta SeamlessM4T v2",
      "category": "multimodal_midia_documentos",
      "github": "https://github.com/facebookresearch/seamless_communication",
      "huggingface": "facebook/seamless-m4t-v2-large",
      "license": "CC-BY-NC-4.0 / MIT (código)",
      "stack": [
        "Python",
        "PyTorch",
        "fairseq2",
        "Audio"
      ],
      "hardware": "GPU recomendada",
      "supports_training": true,
      "summary": "Tradução unificada Texto-Texto, Fala-Texto, Texto-Fala e Fala-Fala para ~100 idiomas."
    },
    {
      "id": "manga-image-translator",
      "name": "Manga Image Translator",
      "category": "multimodal_midia_documentos",
      "github": "https://github.com/zyddnys/manga-image-translator",
      "license": "GPL-3.0",
      "stack": [
        "Python",
        "PyTorch",
        "OCR",
        "Inpainting"
      ],
      "hardware": "GPU recomendada",
      "supports_training": false,
      "summary": "Detecta balões de mangá/HQ, faz OCR, apaga texto com inpainting, traduz e renderiza tipografia."
    },
    {
      "id": "pyvideotrans",
      "name": "pyVideoTrans",
      "category": "multimodal_midia_documentos",
      "github": "https://github.com/jianchang512/pyvideotrans",
      "license": "GPL-3.0",
      "stack": [
        "Python",
        "FFmpeg",
        "Whisper",
        "TTS",
        "WebUI"
      ],
      "hardware": "CPU ou GPU NVIDIA/AMD",
      "supports_training": false,
      "summary": "Workflow completo para tradução de vídeos: reconhecimento de fala, tradução de legendas, dublagem multi-voz e sincronia."
    },
    {
      "id": "videolingo",
      "name": "VideoLingo",
      "category": "multimodal_midia_documentos",
      "github": "https://github.com/Huanshere/VideoLingo",
      "license": "Apache-2.0",
      "stack": [
        "Python",
        "WhisperX",
        "LLM",
        "TTS"
      ],
      "hardware": "GPU recomendada",
      "supports_training": false,
      "summary": "Pipeline completo de transcrição, tradução contextual de legendas, alinhamento palavra-a-palavra e dublagem."
    },
    {
      "id": "pdfmathtranslate",
      "name": "PDFMathTranslate",
      "category": "multimodal_midia_documentos",
      "github": "https://github.com/PDFMathTranslate/PDFMathTranslate",
      "license": "AGPL-3.0",
      "stack": [
        "Python",
        "DocLayout-YOLO",
        "Ollama/Local"
      ],
      "hardware": "CPU / GPU",
      "supports_training": false,
      "summary": "Tradução bilíngue de artigos e livros PDF preservando layout, tabelas e fórmulas matemáticas."
    },
    {
      "id": "bilingual-book-maker",
      "name": "Bilingual Book Maker",
      "category": "multimodal_midia_documentos",
      "github": "https://github.com/yihong0618/bilingual_book_maker",
      "license": "MIT",
      "stack": [
        "Python",
        "EPUB/TXT"
      ],
      "hardware": "CPU (via API local ou Ollama)",
      "supports_training": false,
      "summary": "Traduz e-books (.epub, .txt, .srt) completos para formato bilíngue usando modelos de IA."
    },
    {
      "id": "google-translategemma",
      "name": "Google TranslateGemma (+ Local Service / Web UI / MCP)",
      "category": "llms_traducao",
      "github": "https://github.com/neosun100/translategemma",
      "huggingface": "google/translategemma-4b-it",
      "license": "Gemma Terms / MIT (serviço)",
      "stack": [
        "Python",
        "Ollama",
        "Docker",
        "REST API",
        "MCP",
        "WebGPU"
      ],
      "hardware": "CPU/GPU 4B / 12B / 27B (chunk_size=100)",
      "supports_training": true,
      "summary": "Modelos abertos de tradução da família Gemma para 55 idiomas com chunking inteligente, streaming, REST API, Web UI e integração MCP."
    },
    {
      "id": "bytedance-seed-x-7b",
      "name": "ByteDance Seed-X-7B (Instruct / PPO / Reward Model)",
      "category": "llms_traducao",
      "github": "https://github.com/ByteDance-Seed/Seed-X-7B",
      "huggingface": "ByteDance-Seed/Seed-X-PPO-7B",
      "license": "MIT",
      "stack": [
        "Python",
        "PyTorch",
        "vLLM",
        "PPO",
        "4-bit/8-bit"
      ],
      "hardware": "GPU 8GB+ (4-bit/8-bit) / 16GB+ (FP16)",
      "supports_training": true,
      "summary": "Série open-source de tradução multilíngue de 7B com Instruct, RL/PPO e Reward Model avaliada em FLORES-200 e WMT-25 (sem chat template)."
    },
    {
      "id": "ufal-simulstreaming",
      "name": "UFAL SimulStreaming (Whisper + EuroLLM Simultaneous)",
      "category": "voz_tempo_real_asr",
      "github": "https://github.com/ufal/SimulStreaming",
      "license": "MIT",
      "stack": [
        "Python",
        "PyTorch",
        "Whisper",
        "EuroLLM-9B",
        "TCP Streaming"
      ],
      "hardware": "GPU recomendada (baixa latência)",
      "supports_training": false,
      "summary": "Tradução simultânea de áudio em tempo real fundindo WhisperStreaming + Simul-Whisper (99 idiomas) em cascata com EuroLLM (35 idiomas)."
    },
    {
      "id": "systran-faster-whisper",
      "name": "SYSTRAN Faster-Whisper (CTranslate2 ASR & Speech Translation)",
      "category": "voz_tempo_real_asr",
      "github": "https://github.com/SYSTRAN/faster-whisper",
      "license": "MIT",
      "stack": [
        "Python",
        "CTranslate2",
        "INT8/FP16",
        "VAD"
      ],
      "hardware": "CPU INT8 ou GPU CUDA (até 4x mais rápido)",
      "supports_training": false,
      "summary": "Reimplementação ultrarrápida do Whisper em CTranslate2 que alimenta WhisperX, WhisperLive, speaches e pipelines de tradução ao vivo."
    },
    {
      "id": "modernmt",
      "name": "ModernMT (Neural Adaptive Machine Translation)",
      "category": "treinamento_frameworks",
      "github": "https://github.com/modernmt/modernmt",
      "license": "LGPL-3.0",
      "stack": [
        "Python",
        "Java",
        "Fairseq Transformer",
        "REST API"
      ],
      "hardware": "GPU / Cluster distribuído",
      "supports_training": true,
      "summary": "Tradução neural adaptativa baseada em Fairseq que se adapta em tempo real ao contexto e aprende continuamente com memórias de tradução e correções."
    },
    {
      "id": "funstory-babeldoc",
      "name": "BabelDOC (Scientific PDF Translation & Bilingual Library)",
      "category": "multimodal_midia_documentos",
      "github": "https://github.com/funstory-ai/BabelDOC",
      "license": "AGPL-3.0",
      "stack": [
        "Python",
        "Rust",
        "PDF Layout IR",
        "OCR",
        "Glossary CSV"
      ],
      "hardware": "CPU / GPU (CLI, API Python e PDFMathTranslate-next)",
      "supports_training": false,
      "summary": "Biblioteca e CLI para tradução de artigos/PDFs preservando layout, fórmulas, glossário CSV dinâmico e saída bilíngue lado a lado."
    },
    {
      "id": "pot-desktop",
      "name": "Pot Desktop (Cross-Platform Selection & OCR Translator)",
      "category": "multimodal_midia_documentos",
      "github": "https://github.com/pot-app/pot-desktop",
      "license": "GPL-3.0",
      "stack": [
        "Rust",
        "Tauri",
        "OCR",
        "Ollama",
        "Windows/macOS/Linux/Wayland"
      ],
      "hardware": "Desktop CPU (integração Ollama offline)",
      "supports_training": false,
      "summary": "Aplicativo desktop multiplataforma (incluindo Linux Wayland/KDE/Gnome) para tradução por seleção de tela e OCR com Ollama local."
    },
    {
      "id": "traduzir-paginas-web",
      "name": "Traduzir-paginas-web (TWP Browser Extension)",
      "category": "navegador_e_extensoes",
      "github": "https://github.com/FilipePS/Traduzir-paginas-web",
      "license": "MPL-2.0",
      "stack": [
        "JavaScript",
        "WebExtension",
        "Firefox/Chrome/Edge/Android"
      ],
      "hardware": "Navegador Desktop e Mobile",
      "supports_training": false,
      "summary": "Extensão open-source popular para tradução de páginas web em tempo real (inclusive Firefox Android) com código modular MV2/MV3."
    }
  ]
}
```

## `catalog/catalog_explorer.py`
```python
"""
Explorador CLI do Catálogo Open-Source de IAs de Tradução, Navegador, Treinamento e Avaliação (v3).
Suporta busca livre, filtros por categoria/treinamento, estatísticas e exportação em Markdown/CSV.
"""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

CATALOG_PATH = Path(__file__).resolve().parent / "ai_translation_training_catalog.json"


def load_catalog(path: Path = CATALOG_PATH) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def filter_projects(
    projects: List[Dict[str, Any]],
    category: str | None = None,
    trainable_only: bool = False,
    query: str | None = None,
) -> List[Dict[str, Any]]:
    result = projects
    if category:
        result = [p for p in result if p["category"].lower() == category.lower()]
    if trainable_only:
        result = [p for p in result if p.get("supports_training", False)]
    if query:
        q = query.lower()
        result = [
            p
            for p in result
            if q in p["name"].lower()
            or q in p["summary"].lower()
            or q in p["category"].lower()
            or any(q in s.lower() for s in p.get("stack", []))
        ]
    return result


def summarize_catalog(projects: List[Dict[str, Any]]) -> Dict[str, Any]:
    by_cat = Counter(p["category"] for p in projects)
    trainable = sum(1 for p in projects if p.get("supports_training"))
    return {
        "total_projects": len(projects),
        "trainable_projects": trainable,
        "inference_only_projects": len(projects) - trainable,
        "by_category": dict(by_cat),
    }


def export_markdown(projects: List[Dict[str, Any]]) -> str:
    lines = [
        "| Projeto | Categoria | Treino? | Licença | Hardware | GitHub |",
        "| :--- | :--- | :---: | :--- | :--- | :--- |",
    ]
    for p in projects:
        train_flag = "Sim" if p.get("supports_training") else "Não"
        lines.append(
            f"| **{p['name']}** | `{p['category']}` | {train_flag} | {p['license']} | {p['hardware']} | {p['github']} |"
        )
    return "\n".join(lines)


def export_csv(projects: List[Dict[str, Any]], output_file: str) -> None:
    fieldnames = ["id", "name", "category", "supports_training", "license", "hardware", "stack", "github", "summary"]
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for p in projects:
            row = {k: p.get(k, "") for k in fieldnames}
            row["stack"] = ", ".join(p.get("stack", []))
            writer.writerow(row)


def main():
    parser = argparse.ArgumentParser(description="Explorador do Catálogo de IAs de Tradução e Treinamento v3")
    parser.add_argument("--category", help="Filtrar por categoria exata")
    parser.add_argument("--trainable", action="store_true", help="Mostrar apenas projetos com suporte a treinamento")
    parser.add_argument("--query", help="Busca por texto livre (ex: lora, webgpu, wasm, hunyuan, comet)")
    parser.add_argument("--stats", action="store_true", help="Exibir estatísticas do catálogo")
    parser.add_argument("--markdown", action="store_true", help="Imprimir tabela Markdown")
    parser.add_argument("--export-csv", help="Salvar resultado filtrado em arquivo CSV")
    args = parser.parse_args()

    data = load_catalog()
    filtered = filter_projects(data["projects"], args.category, args.trainable, args.query)

    if args.stats:
        print(json.dumps(summarize_catalog(filtered), ensure_ascii=False, indent=2))
        return
    if args.export_csv:
        export_csv(filtered, args.export_csv)
        print(f"[Catalog] {len(filtered)} projetos exportados para {args.export_csv}")
        return
    if args.markdown:
        print(export_markdown(filtered))
        return

    print(f"=== {data['catalog_name']} (v{data['version']}) — {len(filtered)} projetos ===\n")
    for p in filtered:
        train_lbl = "Treino + Inferência" if p.get("supports_training") else "Inferência"
        print(f"- {p['name']} [{p['category']}] ({train_lbl}) | {p['license']}")
        print(f"  Stack: {', '.join(p['stack'])} | Hardware: {p['hardware']}")
        print(f"  GitHub: {p['github']}")
        print(f"  Resumo: {p['summary']}\n")


if __name__ == "__main__":
    main()
```

## `catalog/dashboard.html`
```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Catálogo Interativo — IAs Open-Source de Tradução, Voz & Treinamento v4 (46 Projetos)</title>
  <style>
    :root { --bg:#0b1120; --panel:#111827; --card:#1e293b; --border:#334155; --text:#f1f5f9; --muted:#94a3b8; --accent:#38bdf8; --green:#34d399; }
    * { box-sizing:border-box; font-family:system-ui,-apple-system,sans-serif; }
    body { margin:0; background:var(--bg); color:var(--text); padding:24px; }
    .wrap { max-width:1280px; margin:0 auto; }
    header { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:16px; margin-bottom:20px; }
    h1 { margin:0; font-size:1.5rem; }
    .kpis { display:flex; gap:12px; flex-wrap:wrap; }
    .kpi { background:var(--card); border:1px solid var(--border); border-radius:10px; padding:10px 16px; font-size:0.9rem; }
    .kpi strong { color:var(--accent); font-size:1.15rem; }
    .filters { display:flex; flex-wrap:wrap; gap:12px; margin-bottom:20px; background:var(--panel); padding:14px; border-radius:12px; border:1px solid var(--border); }
    input, select, button { background:#0b1220; color:var(--text); border:1px solid var(--border); border-radius:8px; padding:9px 12px; font-size:0.92rem; }
    input { flex:1; min-width:240px; }
    label.chk { display:flex; align-items:center; gap:6px; font-size:0.92rem; cursor:pointer; }
    .grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(340px, 1fr)); gap:16px; }
    .card { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; display:flex; flex-direction:column; gap:10px; }
    .card-top { display:flex; justify-content:space-between; align-items:flex-start; gap:8px; }
    .card h2 { margin:0; font-size:1.08rem; }
    .badge { font-size:0.74rem; padding:3px 8px; border-radius:999px; background:#0f172a; border:1px solid var(--border); color:var(--accent); white-space:nowrap; }
    .badge.train { color:var(--green); border-color:#065f46; }
    .summary { margin:0; font-size:0.88rem; color:#cbd5e1; line-height:1.45; }
    .meta { font-size:0.8rem; color:var(--muted); display:flex; flex-direction:column; gap:4px; }
    .tags { display:flex; flex-wrap:wrap; gap:6px; }
    .tag { font-size:0.74rem; background:#0f172a; padding:2px 7px; border-radius:6px; color:#cbd5e1; }
    a.link { margin-top:auto; color:var(--accent); text-decoration:none; font-weight:600; font-size:0.86rem; }
    a.link:hover { text-decoration:underline; }
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <h1>Catálogo Open-Source de IAs de Tradução, Voz, OCR & Treinamento (v4.0 — 46 Projetos)</h1>
        <div style="color:var(--muted);font-size:0.9rem;margin-top:4px;">Funciona 100% offline direto no navegador — filtre modelos, frameworks de treino, extensões e métricas.</div>
      </div>
      <div class="kpis">
        <div class="kpi">Exibindo: <strong id="shownCount">0</strong></div>
        <div class="kpi">Com Treinamento: <strong id="trainCount">0</strong></div>
      </div>
    </header>

    <div class="filters">
      <input id="searchInput" type="search" placeholder="Buscar por nome, stack (LoRA, WebGPU, ONNX, Rust, OCR, COMET)..." />
      <select id="catSelect"><option value="">Todas as categorias</option></select>
      <label class="chk"><input type="checkbox" id="trainOnly" /> Somente com suporte a Treinamento</label>
      <button id="exportJsonBtn" type="button">Baixar JSON Filtrado</button>
    </div>

    <div class="grid" id="grid"></div>
  </div>

  <script>
    const CATALOG = {"catalog_name": "Catálogo Completo Open-Source de IAs de Tradução, Voz Tempo Real, Navegador, OCR e Treinamento", "version": "4.0.0", "categories": ["inferencia_offline", "modelos_multilingues_nmt", "llms_traducao", "treinamento_frameworks", "curadoria_dados_corpus", "avaliacao_metricas", "navegador_e_extensoes", "multimodal_midia_documentos", "voz_tempo_real_asr"], "projects": [{"id": "argos-translate", "name": "Argos Translate", "category": "inferencia_offline", "github": "https://github.com/argosopentech/argos-translate", "license": "MIT", "stack": ["Python", "CTranslate2", "SentencePiece"], "hardware": "CPU (leve) ou GPU", "supports_training": false, "summary": "Tradução neural 100% offline com pacotes .argosmodel; motor base do LibreTranslate."}, {"id": "libretranslate", "name": "LibreTranslate", "category": "inferencia_offline", "github": "https://github.com/LibreTranslate/LibreTranslate", "license": "AGPL-3.0", "stack": ["Python", "Flask", "Argos Translate"], "hardware": "CPU ou GPU", "supports_training": false, "summary": "Servidor API REST e interface Web auto-hospedável de tradução open-source."}, {"id": "ltengine", "name": "LibreTranslate LTEngine", "category": "llms_traducao", "github": "https://github.com/LibreTranslate/LTEngine", "license": "AGPL-3.0", "stack": ["Rust", "llama.cpp"], "hardware": "CPU / GPU (GGUF)", "supports_training": false, "summary": "Motor em Rust + llama.cpp para tradução via LLMs GGUF locais compatível com a API LibreTranslate."}, {"id": "ctranslate2", "name": "OpenNMT CTranslate2", "category": "inferencia_offline", "github": "https://github.com/OpenNMT/CTranslate2", "license": "MIT", "stack": ["C++", "Python", "CUDA", "AVX2"], "hardware": "CPU INT8 / GPU FP16", "supports_training": false, "summary": "Motor C++ de inferência ultrarrápida com quantização INT8/FP16 para NLLB, Marian, OpenNMT e Whisper."}, {"id": "nllb-200", "name": "Meta NLLB-200 (Fairseq)", "category": "modelos_multilingues_nmt", "github": "https://github.com/facebookresearch/fairseq", "huggingface": "facebook/nllb-200-distilled-600M", "license": "CC-BY-NC-4.0 / MIT (código)", "stack": ["Python", "PyTorch", "Transformers"], "hardware": "CPU (600M) / GPU (1.3B, 3.3B, 54B MoE)", "supports_training": true, "summary": "Tradução neural direta entre 200 idiomas, incluindo idiomas de baixos recursos."}, {"id": "madlad-400", "name": "Google MADLAD-400", "category": "modelos_multilingues_nmt", "github": "https://github.com/google-research/google-research", "huggingface": "google/madlad400-3b-mt", "license": "Apache-2.0", "stack": ["Python", "PyTorch", "T5/Transformers"], "hardware": "GPU (3B / 7B / 10B)", "supports_training": true, "summary": "Família de modelos T5 multilíngues cobrindo mais de 400 idiomas com excelente desempenho em pares raros."}, {"id": "m2m-100", "name": "Meta M2M-100", "category": "modelos_multilingues_nmt", "github": "https://github.com/facebookresearch/fairseq/tree/main/examples/m2m_100", "huggingface": "facebook/m2m100_418M", "license": "MIT", "stack": ["Python", "PyTorch", "Transformers"], "hardware": "CPU ou GPU (418M / 1.2B)", "supports_training": true, "summary": "Primeiro modelo multilíngue many-to-many não centrado em inglês, traduzindo diretamente entre 100 idiomas."}, {"id": "opus-mt", "name": "Helsinki-NLP OPUS-MT", "category": "modelos_multilingues_nmt", "github": "https://github.com/Helsinki-NLP/Opus-MT", "huggingface": "Helsinki-NLP/opus-mt-tc-big-en-pt", "license": "Apache-2.0 / CC-BY-4.0", "stack": ["Python", "MarianNMT", "Transformers"], "hardware": "CPU muito rápido (~300MB/par)", "supports_training": true, "summary": "Mais de 1.000 modelos leves e especializados treinados no corpus OPUS."}, {"id": "hunyuan-mt", "name": "Tencent HY-MT1.5 / Hunyuan-MT", "category": "llms_traducao", "github": "https://github.com/Tencent-Hunyuan/HY-MT", "huggingface": "tencent/HY-MT1.5-1.8B", "license": "Tencent Hunyuan Open License", "stack": ["Python", "PyTorch", "vLLM", "GGUF", "LLaMA-Factory"], "hardware": "CPU/Edge (1.8B GGUF/INT4) ou GPU (7B FP8/BF16)", "supports_training": true, "summary": "Modelos especializados de 1.8B e 7B para 33+ idiomas com intervenção terminológica, contexto e preservação de tags."}, {"id": "tower-llm", "name": "Unbabel TowerLLM / TowerInstruct", "category": "llms_traducao", "github": "https://github.com/deep-spin/tower-eval", "huggingface": "Unbabel/TowerInstruct-7B-v0.2", "license": "CC-BY-NC-4.0 / Apache-2.0 (código)", "stack": ["Python", "PyTorch", "Transformers", "vLLM"], "hardware": "GPU 8GB+ (4-bit) / 16GB+ (FP16)", "supports_training": true, "summary": "LLMs multilíngues especializados em tradução, pós-edição, estimativa de qualidade e glossários."}, {"id": "alma-r", "name": "ALMA / ALMA-R", "category": "llms_traducao", "github": "https://github.com/fe1ixxu/ALMA", "huggingface": "haoranxu/ALMA-7B-R", "license": "MIT", "stack": ["Python", "PyTorch", "LoRA", "CPO"], "hardware": "GPU 8GB+ (4-bit)", "supports_training": true, "summary": "Paradigma de fine-tuning em dois estágios + CPO (Contrastive Preference Optimization) para LLMs de tradução."}, {"id": "agentic-translation-company", "name": "Agentic AI Translation Company", "category": "llms_traducao", "github": "https://github.com/Max-Lee-explore/agentic-ai-translation-company", "license": "MIT", "stack": ["Python", "Multi-Agent", "LLM"], "hardware": "CPU/GPU via LLM local ou API", "supports_training": false, "summary": "Arquitetura multiagente com papéis de tradutor, revisor terminológico e editor final."}, {"id": "eole-opennmt", "name": "Eole (Sucessor do OpenNMT-py)", "category": "treinamento_frameworks", "github": "https://github.com/eole-nlp/eole", "license": "MIT", "stack": ["Python", "PyTorch", "LoRA", "FlashAttention"], "hardware": "GPU (1+ GPUs)", "supports_training": true, "summary": "Framework modular moderno dos criadores do OpenNMT-py para treinar NMT, LLMs e estimadores de qualidade."}, {"id": "opennmt-py", "name": "OpenNMT-py", "category": "treinamento_frameworks", "github": "https://github.com/OpenNMT/OpenNMT-py", "license": "MIT", "stack": ["Python", "PyTorch"], "hardware": "GPU", "supports_training": true, "summary": "Framework clássico de treinamento Transformer NMT e fine-tuning LoRA/4-bit com exportação direta para CTranslate2."}, {"id": "marian-nmt", "name": "MarianNMT", "category": "treinamento_frameworks", "github": "https://github.com/marian-nmt/marian", "license": "MIT", "stack": ["C++", "CUDA", "Intel MKL"], "hardware": "Multi-GPU (treino) / CPU (inferência)", "supports_training": true, "summary": "Framework C++ de altíssima eficiência usado pela Microsoft, Mozilla (Bergamot) e Helsinki-NLP."}, {"id": "fairseq2", "name": "Meta fairseq2", "category": "treinamento_frameworks", "github": "https://github.com/facebookresearch/fairseq2", "license": "MIT", "stack": ["Python", "C++", "PyTorch"], "hardware": "GPU", "supports_training": true, "summary": "Sucessor moderno do fairseq da Meta para treinar modelos de tradução, fala e linguagem em larga escala."}, {"id": "sockeye", "name": "AWS Sockeye", "category": "treinamento_frameworks", "github": "https://github.com/awslabs/sockeye", "license": "Apache-2.0", "stack": ["Python", "PyTorch"], "hardware": "GPU", "supports_training": true, "summary": "Framework de produção da Amazon para treinamento e inferência rápida de modelos Sequence-to-Sequence."}, {"id": "joeynmt", "name": "JoeyNMT", "category": "treinamento_frameworks", "github": "https://github.com/joeynmt/joeynmt", "license": "Apache-2.0", "stack": ["Python", "PyTorch"], "hardware": "CPU / GPU (didático e pesquisa)", "supports_training": true, "summary": "Framework minimalista e altamente legível para aprender e prototipar arquiteturas NMT do zero."}, {"id": "opus-mt-train", "name": "OPUS-MT-train", "category": "treinamento_frameworks", "github": "https://github.com/Helsinki-NLP/OPUS-MT-train", "license": "MIT", "stack": ["Makefile", "Marian", "Python"], "hardware": "GPU", "supports_training": true, "summary": "Receitas completas para baixar dados do OPUS, tokenizar com SentencePiece e treinar modelos multilíngues."}, {"id": "mt-finetune-nllb", "name": "MT-Finetune-NLLB (DSFSI)", "category": "treinamento_frameworks", "github": "https://github.com/dsfsi/mt-finetune-nllb", "license": "MIT", "stack": ["Python", "Transformers", "COMET", "SacreBLEU"], "hardware": "GPU", "supports_training": true, "summary": "Pipeline completo para fine-tuning de NLLB-200, incluindo adição de novos tokens de idioma e avaliação automática."}, {"id": "finetune-translation-nmt-llm", "name": "Finetune Translation (NLLB + Llama)", "category": "treinamento_frameworks", "github": "https://github.com/barbaroo/finetune_translation", "license": "MIT", "stack": ["Python", "YAML", "LoRA", "NLLB", "Llama"], "hardware": "GPU", "supports_training": true, "summary": "Configurações reproduzíveis para fine-tuning comparativo de NLLB-200 e LLMs com dados paralelos e sintéticos."}, {"id": "llama-factory", "name": "LLaMA-Factory", "category": "treinamento_frameworks", "github": "https://github.com/hiyouga/LLaMA-Factory", "license": "Apache-2.0", "stack": ["Python", "PyTorch", "LoRA", "QLoRA", "DeepSpeed"], "hardware": "GPU (1+ GPUs)", "supports_training": true, "summary": "Suite unificada de fine-tuning (SFT, LoRA, DPO, ORPO) usada oficialmente para treinar modelos como Hunyuan-MT e Qwen."}, {"id": "sentencepiece", "name": "Google SentencePiece", "category": "curadoria_dados_corpus", "github": "https://github.com/google/sentencepiece", "license": "Apache-2.0", "stack": ["C++", "Python"], "hardware": "CPU", "supports_training": true, "summary": "Tokenizador subword independente de idioma (BPE e Unigram) essencial para treinar modelos NMT do zero."}, {"id": "opusfilter", "name": "Helsinki-NLP OpusFilter", "category": "curadoria_dados_corpus", "github": "https://github.com/Helsinki-NLP/OpusFilter", "license": "MIT", "stack": ["Python", "YAML", "OpusTools"], "hardware": "CPU / GPU", "supports_training": true, "summary": "Toolkit configurável em YAML para filtrar, limpar e combinar corpora paralelos (idioma, alinhamento, embeddings)."}, {"id": "bicleaner", "name": "Bitextor Bicleaner", "category": "curadoria_dados_corpus", "github": "https://github.com/bitextor/bicleaner", "license": "GPL-3.0", "stack": ["Python", "KenLM"], "hardware": "CPU", "supports_training": true, "summary": "Classificador para detectar e pontuar pares de frases ruidosos ou mal alinhados em corpora paralelos."}, {"id": "unbabel-comet", "name": "Unbabel COMET & XCOMET", "category": "avaliacao_metricas", "github": "https://github.com/Unbabel/COMET", "license": "Apache-2.0", "stack": ["Python", "PyTorch", "XLM-R"], "hardware": "CPU / GPU", "supports_training": true, "summary": "Métrica neural estado da arte para avaliação de tradução com referência (COMET), sem referência (CometKiwi) e XCOMET."}, {"id": "sacrebleu", "name": "SacreBLEU", "category": "avaliacao_metricas", "github": "https://github.com/mjpost/sacrebleu", "license": "Apache-2.0", "stack": ["Python"], "hardware": "CPU", "supports_training": false, "summary": "Padrão oficial WMT para métricas reproduzíveis BLEU, chrF, chrF++ e TER com assinatura de versão."}, {"id": "mozilla-translations", "name": "Mozilla Firefox Translations (Bergamot)", "category": "navegador_e_extensoes", "github": "https://github.com/mozilla/translations", "license": "MPL-2.0", "stack": ["C++", "WebAssembly", "JavaScript", "Marian"], "hardware": "CPU no Navegador (WASM)", "supports_training": true, "summary": "Pipeline completo de treinamento de modelos destilados + inferência local em WebAssembly no navegador."}, {"id": "transformers-js", "name": "Hugging Face Transformers.js", "category": "navegador_e_extensoes", "github": "https://github.com/huggingface/transformers.js", "license": "Apache-2.0", "stack": ["JavaScript", "ONNX Runtime Web", "WebGPU/WASM"], "hardware": "Navegador (WebGPU ou WASM)", "supports_training": false, "summary": "Executa modelos ONNX quantizados (NLLB-200, OPUS-MT, M2M100) diretamente no navegador sem backend."}, {"id": "translate-browser-extension", "name": "TRANSLATE! Browser Extension (WASM/WebGPU)", "category": "navegador_e_extensoes", "github": "https://github.com/MikkoParkkola/translate-browser-extension", "license": "MIT", "stack": ["TypeScript", "WebAssembly", "WebGPU", "Manifest V3"], "hardware": "Navegador (Chrome & Firefox)", "supports_training": false, "summary": "Extensão completa para páginas dinâmicas (MutationObserver) e PDFs com OPUS-MT, TranslateGemma, NLLB-200 e WebMCP."}, {"id": "sakutto", "name": "Sakutto On-Device LLM Extension", "category": "navegador_e_extensoes", "github": "https://github.com/jammaru/sakutto", "license": "MIT", "stack": ["TypeScript", "wllama", "WebGPU", "WASM"], "hardware": "Navegador (WebGPU / CPU local)", "supports_training": false, "summary": "Extensão open-source 100% local-first usando PLaMo via wllama para páginas, seleções, legendas de vídeo e PDFs."}, {"id": "kiss-translator", "name": "KISS Translator", "category": "navegador_e_extensoes", "github": "https://github.com/fishjar/kiss-translator", "license": "GPL-3.0", "stack": ["JavaScript", "Browser Extension", "Userscript"], "hardware": "Navegador (Chrome / Firefox / Edge / Tampermonkey)", "supports_training": false, "summary": "Extensão e userscript open-source de tradução bilíngue lado a lado com suporte a APIs locais e customizadas."}, {"id": "seamless-m4t", "name": "Meta SeamlessM4T v2", "category": "multimodal_midia_documentos", "github": "https://github.com/facebookresearch/seamless_communication", "huggingface": "facebook/seamless-m4t-v2-large", "license": "CC-BY-NC-4.0 / MIT (código)", "stack": ["Python", "PyTorch", "fairseq2", "Audio"], "hardware": "GPU recomendada", "supports_training": true, "summary": "Tradução unificada Texto-Texto, Fala-Texto, Texto-Fala e Fala-Fala para ~100 idiomas."}, {"id": "manga-image-translator", "name": "Manga Image Translator", "category": "multimodal_midia_documentos", "github": "https://github.com/zyddnys/manga-image-translator", "license": "GPL-3.0", "stack": ["Python", "PyTorch", "OCR", "Inpainting"], "hardware": "GPU recomendada", "supports_training": false, "summary": "Detecta balões de mangá/HQ, faz OCR, apaga texto com inpainting, traduz e renderiza tipografia."}, {"id": "pyvideotrans", "name": "pyVideoTrans", "category": "multimodal_midia_documentos", "github": "https://github.com/jianchang512/pyvideotrans", "license": "GPL-3.0", "stack": ["Python", "FFmpeg", "Whisper", "TTS", "WebUI"], "hardware": "CPU ou GPU NVIDIA/AMD", "supports_training": false, "summary": "Workflow completo para tradução de vídeos: reconhecimento de fala, tradução de legendas, dublagem multi-voz e sincronia."}, {"id": "videolingo", "name": "VideoLingo", "category": "multimodal_midia_documentos", "github": "https://github.com/Huanshere/VideoLingo", "license": "Apache-2.0", "stack": ["Python", "WhisperX", "LLM", "TTS"], "hardware": "GPU recomendada", "supports_training": false, "summary": "Pipeline completo de transcrição, tradução contextual de legendas, alinhamento palavra-a-palavra e dublagem."}, {"id": "pdfmathtranslate", "name": "PDFMathTranslate", "category": "multimodal_midia_documentos", "github": "https://github.com/PDFMathTranslate/PDFMathTranslate", "license": "AGPL-3.0", "stack": ["Python", "DocLayout-YOLO", "Ollama/Local"], "hardware": "CPU / GPU", "supports_training": false, "summary": "Tradução bilíngue de artigos e livros PDF preservando layout, tabelas e fórmulas matemáticas."}, {"id": "bilingual-book-maker", "name": "Bilingual Book Maker", "category": "multimodal_midia_documentos", "github": "https://github.com/yihong0618/bilingual_book_maker", "license": "MIT", "stack": ["Python", "EPUB/TXT"], "hardware": "CPU (via API local ou Ollama)", "supports_training": false, "summary": "Traduz e-books (.epub, .txt, .srt) completos para formato bilíngue usando modelos de IA."}, {"id": "google-translategemma", "name": "Google TranslateGemma (+ Local Service / Web UI / MCP)", "category": "llms_traducao", "github": "https://github.com/neosun100/translategemma", "huggingface": "google/translategemma-4b-it", "license": "Gemma Terms / MIT (serviço)", "stack": ["Python", "Ollama", "Docker", "REST API", "MCP", "WebGPU"], "hardware": "CPU/GPU 4B / 12B / 27B (chunk_size=100)", "supports_training": true, "summary": "Modelos abertos de tradução da família Gemma para 55 idiomas com chunking inteligente, streaming, REST API, Web UI e integração MCP."}, {"id": "bytedance-seed-x-7b", "name": "ByteDance Seed-X-7B (Instruct / PPO / Reward Model)", "category": "llms_traducao", "github": "https://github.com/ByteDance-Seed/Seed-X-7B", "huggingface": "ByteDance-Seed/Seed-X-PPO-7B", "license": "MIT", "stack": ["Python", "PyTorch", "vLLM", "PPO", "4-bit/8-bit"], "hardware": "GPU 8GB+ (4-bit/8-bit) / 16GB+ (FP16)", "supports_training": true, "summary": "Série open-source de tradução multilíngue de 7B com Instruct, RL/PPO e Reward Model avaliada em FLORES-200 e WMT-25 (sem chat template)."}, {"id": "ufal-simulstreaming", "name": "UFAL SimulStreaming (Whisper + EuroLLM Simultaneous)", "category": "voz_tempo_real_asr", "github": "https://github.com/ufal/SimulStreaming", "license": "MIT", "stack": ["Python", "PyTorch", "Whisper", "EuroLLM-9B", "TCP Streaming"], "hardware": "GPU recomendada (baixa latência)", "supports_training": false, "summary": "Tradução simultânea de áudio em tempo real fundindo WhisperStreaming + Simul-Whisper (99 idiomas) em cascata com EuroLLM (35 idiomas)."}, {"id": "systran-faster-whisper", "name": "SYSTRAN Faster-Whisper (CTranslate2 ASR & Speech Translation)", "category": "voz_tempo_real_asr", "github": "https://github.com/SYSTRAN/faster-whisper", "license": "MIT", "stack": ["Python", "CTranslate2", "INT8/FP16", "VAD"], "hardware": "CPU INT8 ou GPU CUDA (até 4x mais rápido)", "supports_training": false, "summary": "Reimplementação ultrarrápida do Whisper em CTranslate2 que alimenta WhisperX, WhisperLive, speaches e pipelines de tradução ao vivo."}, {"id": "modernmt", "name": "ModernMT (Neural Adaptive Machine Translation)", "category": "treinamento_frameworks", "github": "https://github.com/modernmt/modernmt", "license": "LGPL-3.0", "stack": ["Python", "Java", "Fairseq Transformer", "REST API"], "hardware": "GPU / Cluster distribuído", "supports_training": true, "summary": "Tradução neural adaptativa baseada em Fairseq que se adapta em tempo real ao contexto e aprende continuamente com memórias de tradução e correções."}, {"id": "funstory-babeldoc", "name": "BabelDOC (Scientific PDF Translation & Bilingual Library)", "category": "multimodal_midia_documentos", "github": "https://github.com/funstory-ai/BabelDOC", "license": "AGPL-3.0", "stack": ["Python", "Rust", "PDF Layout IR", "OCR", "Glossary CSV"], "hardware": "CPU / GPU (CLI, API Python e PDFMathTranslate-next)", "supports_training": false, "summary": "Biblioteca e CLI para tradução de artigos/PDFs preservando layout, fórmulas, glossário CSV dinâmico e saída bilíngue lado a lado."}, {"id": "pot-desktop", "name": "Pot Desktop (Cross-Platform Selection & OCR Translator)", "category": "multimodal_midia_documentos", "github": "https://github.com/pot-app/pot-desktop", "license": "GPL-3.0", "stack": ["Rust", "Tauri", "OCR", "Ollama", "Windows/macOS/Linux/Wayland"], "hardware": "Desktop CPU (integração Ollama offline)", "supports_training": false, "summary": "Aplicativo desktop multiplataforma (incluindo Linux Wayland/KDE/Gnome) para tradução por seleção de tela e OCR com Ollama local."}, {"id": "traduzir-paginas-web", "name": "Traduzir-paginas-web (TWP Browser Extension)", "category": "navegador_e_extensoes", "github": "https://github.com/FilipePS/Traduzir-paginas-web", "license": "MPL-2.0", "stack": ["JavaScript", "WebExtension", "Firefox/Chrome/Edge/Android"], "hardware": "Navegador Desktop e Mobile", "supports_training": false, "summary": "Extensão open-source popular para tradução de páginas web em tempo real (inclusive Firefox Android) com código modular MV2/MV3."}]};
    const searchEl = document.getElementById("searchInput");
    const catEl = document.getElementById("catSelect");
    const trainEl = document.getElementById("trainOnly");
    const gridEl = document.getElementById("grid");
    const shownEl = document.getElementById("shownCount");
    const trainCountEl = document.getElementById("trainCount");

    CATALOG.categories.forEach(c => {
      const opt = document.createElement("option");
      opt.value = c;
      opt.textContent = c.replaceAll("_", " ");
      catEl.appendChild(opt);
    });

    function getFiltered() {
      const q = searchEl.value.trim().toLowerCase();
      const cat = catEl.value;
      const onlyTrain = trainEl.checked;
      return CATALOG.projects.filter(p => {
        if (cat && p.category !== cat) return false;
        if (onlyTrain && !p.supports_training) return false;
        if (q) {
          const hay = (p.name + " " + p.summary + " " + p.category + " " + p.hardware + " " + p.stack.join(" ")).toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
    }

    function render() {
      const list = getFiltered();
      shownEl.textContent = list.length;
      trainCountEl.textContent = list.filter(p => p.supports_training).length;
      gridEl.innerHTML = list.map(p => `
        <article class="card">
          <div class="card-top">
            <h2>${p.name}</h2>
            <span class="badge ${p.supports_training ? 'train' : ''}">${p.supports_training ? 'Treino + Inferência' : 'Inferência'}</span>
          </div>
          <p class="summary">${p.summary}</p>
          <div class="tags">${p.stack.map(s => `<span class="tag">${s}</span>`).join("")}</div>
          <div class="meta">
            <div><strong>Categoria:</strong> ${p.category}</div>
            <div><strong>Hardware:</strong> ${p.hardware} | <strong>Licença:</strong> ${p.license}</div>
          </div>
          <a class="link" href="${p.github}" target="_blank" rel="noopener">Abrir no GitHub →</a>
        </article>
      `).join("");
    }

    document.getElementById("exportJsonBtn").addEventListener("click", () => {
      const blob = new Blob([JSON.stringify(getFiltered(), null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "catalogo_traducao_filtrado.json";
      a.click();
    });

    searchEl.addEventListener("input", render);
    catEl.addEventListener("change", render);
    trainEl.addEventListener("change", render);
    render();
  </script>
</body>
</html>
```

## `docker-compose.yml`
```yaml
version: "3.9"

services:
  libretranslate:
    image: libretranslate/libretranslate:latest
    container_name: libretranslate_open_ai
    ports:
      - "5000:5000"
    environment:
      - LT_LOAD_ONLY=en,pt,es,fr,de,ja,zh
      - LT_UPDATE_MODELS=true
    restart: unless-stopped

  ollama:
    image: ollama/ollama:latest
    container_name: ollama_translator
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    restart: unless-stopped

volumes:
  ollama_data:
```

## `requirements.txt`
```text
# Núcleo PyTorch & Hugging Face (NLLB-200, MarianMT, MADLAD-400, M2M100, HY-MT, SeamlessM4T)
torch>=2.2.0
transformers>=4.46.0
datasets>=2.20.0
sentencepiece>=0.2.0
sacremoses>=0.1.1
accelerate>=0.33.0

# Fine-Tuning Eficiente de LLMs (LoRA / QLoRA 4-bit)
peft>=0.12.0
bitsandbytes>=0.43.0
trl>=0.9.6

# Tradução 100% Offline Leve (Argos Translate)
argostranslate>=1.9.6

# Motor de Inferência Ultrarrápido em C++ (CTranslate2) e Export ONNX
ctranslate2>=4.3.1
# Opcional para exportar ONNX (Transformers.js):
# optimum[onnxruntime]>=1.22.0

# Áudio Multimodal (SeamlessM4T)
torchaudio>=2.2.0
soundfile>=0.12.1
scipy>=1.13.0

# Avaliação Científica de Tradução (BLEU, chrF++, TER, COMET)
sacrebleu>=2.4.2
# Opcional para métrica neural Unbabel COMET:
# unbabel-comet>=2.2.2

# Servidor Web / API REST & Clientes HTTP
fastapi>=0.115.0
uvicorn[standard]>=0.30.0
pydantic>=2.8.0
httpx>=0.27.0
python-multipart>=0.0.9
PyYAML>=6.0.1

# Voz em Tempo Real (Faster-Whisper) e PDF Bilíngue
faster-whisper>=1.0.3
pypdf>=4.3.1
```
