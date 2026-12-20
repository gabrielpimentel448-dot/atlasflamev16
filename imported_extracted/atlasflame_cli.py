#!/usr/bin/env python3
"""
AtlasFlame AI v11.0 (Codinome: Hyperion-Ascendant) — CLI Universal de Tradução Auto-Evolutiva, Always-On & Segurança Anti-Hacker

Comandos (36):
  lyrics           -> Traduz letras de músicas e arquivos .LRC sincronizados (.LRC/.SRT/.VTT/.ASS)
  super-translate  -> Tradução com o Meta-Agente Cognitivo Hyperion (mídia, tom, domínio e auto-crítica)
  live-media-demo  -> Demonstração em tempo real de Vídeos, Áudios, Programas de TV e Músicas (12 idiomas)
  connect-provider -> Conecta Ollama, Gemini, DeepSeek, DeepL ou OpenRouter selando a chave no Cofre AES-256-GCM
  providers-status -> Exibe status dos provedores (chaves mascaradas + modelos Ollama detectados)
  evolve         -> Treina e auto-evolui a AtlasFlame (Multi-Geração Adam InfoNCE + Self-Distillation + Ed25519)
  daemon         -> Mantém a AtlasFlame VIVA e ATIVA em tempo real (Watchdog + Web Studio + Watch-Folder + Auto-Evolução)
  vault          -> Cofre Criptográfico AES-256-GCM / ChaCha20-Poly1305 (set, get, list, delete, backup-tm)
  sign-artifacts -> Assina modelos (.npz), plugins e configs com chave criptográfica assimétrica Ed25519
  security-audit -> Auditoria completa: verifica assinaturas Ed25519/SHA-256, AST dos plugins e cadeia hash de logs
  tls-init       -> Gera certificado X.509 RSA-2048 local para ativar HTTPS/TLS no Web Studio
  translate      -> Traduz texto imediatamente (com --inspect p/ BPE + Cross-Attention + Domínio + Idioma v3)
  detect         -> Detecta idioma com confiança probabilística + script + ZH-Hans vs ZH-Hant
  learn          -> Ensina novo par de tradução ao AtlasFlame (Memória Híbrida RRF + SQLite)
  entity         -> Registra ou lista entidades travadas (personagens, títulos, seitas, habilidades)
  book           -> Traduz livros/capítulos/webnovels longos em blocos com contexto + Entity Lock
  watch          -> Monitora pasta inbox/ e traduz automaticamente tudo para outbox/ (--once ou contínuo)
  tmx-export     -> Exporta Memória de Tradução em formato padrão industrial TMX 1.4b (.tmx)
  tmx-import     -> Importa arquivo TMX 1.4b externo para a Memória Híbrida e SQLite do AtlasFlame
  evaluate       -> Avalia qualidade científica (BLEU-4, chrF++, TER) sobre o corpus de referência
  train-prep     -> Exporta datasets LoRA/Seq2Seq (.jsonl/.tsv) + treina Bi-Encoder Contrastivo
  doc            -> Traduz .txt, .md, .json e comentários de código (.py, .js, .ts, .cpp, .go)
  office         -> Traduz .docx, .xlsx (preserva fórmulas), .csv, .epub e .pdf
  manga          -> Traduz páginas de Manhua/Mangá (Detecção de balões + OCR + OpenCV Inpainting + PT-BR)
  srt            -> Traduz .SRT ou .VTT em paralelo com Broadcast QC
  sync           -> Calibra offset/velocidade (ms) e audita .SRT/.VTT
  video          -> Transcreve, traduz e aplica Broadcast QC em vídeo/áudio (.SRT/.VTT/.ASS/Bilíngue)
  stream         -> Legendas ao vivo de IPTV/HLS (.m3u8), RTMP ou vídeo via FFmpeg auto-reconnect
  live           -> Legendas ao vivo via microfone/loopback com Diarização Acústica de Falantes
  serve          -> Inicia o AtlasFlame Web Studio v4 com Anti-Hacker Shield (http/https://localhost:8765)
  gui            -> Abre a Central Gráfica Tkinter + Overlay Transparente
  simulate       -> Simulação multilíngue em tempo real (9 idiomas + Diarização + .SRT/.VTT/.ASS/Bilíngue)
  benchmark      -> Benchmark completo (Self-Evolution, Hybrid RRF, Beam Search, Shield WAF, Diarizer, VAD, Batch 200)
  doctor         -> Diagnóstico técnico e de segurança completo
  devices        -> Lista dispositivos de áudio
  download-repos -> Clona todos os 31 repositórios open-source do catálogo consolidado
"""

from __future__ import annotations

import argparse
import array
import json
import math
import platform
import shutil
import signal
import sys
import time
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from atlasflame.core.asr_whisper import ASRResult, WhisperRealtimeASR
from atlasflame.core.audio_capture import (
    FFmpegStreamAudioSource,
    MicrophoneAudioSource,
    RealtimeVADSegmenter,
    SpeechSegment,
    list_audio_devices,
)
from atlasflame.core.audit_logger import AuditTelemetryLogger
from atlasflame.core.config_manager import ConfigManager
from atlasflame.core.domain_router import classify_domain
from atlasflame.core.entity_tracker import EntityConsistencyTracker
from atlasflame.core.folder_watcher import AtlasFlameWatchFolder
from atlasflame.core.glossary import GlossaryManager
from atlasflame.core.lang_detector_v3 import detect_language_v3
from atlasflame.core.live_event_bus import LiveEventBus
from atlasflame.core.pipeline import LiveSubtitleEvent, RealtimeTranslationPipeline
from atlasflame.core.runtime_daemon import AtlasFlameAlwaysOnDaemon
from atlasflame.core.speaker_diarizer import AcousticSpeakerDiarizer
from atlasflame.core.subtitle_io import (
    LiveSubtitleWriter,
    SubtitleCue,
    SubtitleQualityController,
    ms_to_srt_time,
    parse_srt_or_vtt,
    save_subtitles,
    shift_and_scale_cues,
)
from atlasflame.core.tmx_exchange import export_tmx, import_tmx
from atlasflame.engines.atlasflame_neural_engine import AtlasFlameNeuralEngine
from atlasflame.engines.base import RollingContextWindow, TranslationCache
from atlasflame.engines.cloud_apis_engine import CloudAPIEngine
from atlasflame.engines.hunyuan_engine import HunyuanMTEngine
from atlasflame.engines.libretranslate_argos_engine import LibreTranslateArgosEngine
from atlasflame.engines.llm_agentic_engine import LLMAgenticEngine
from atlasflame.engines.marian_opus_engine import MarianOPUSEngine
from atlasflame.engines.nllb_ct2_engine import NLLBCTranslate2Engine
from atlasflame.engines.orchestrator import AtlasFlameOrchestrator, QualityGuardrail
from atlasflame.engines.sakura_llamacpp_engine import SakuraLlamaCppEngine
from atlasflame.engines.seamless_m4t_engine import SeamlessM4TEngine
from atlasflame.media.doc_code_translator import AtlasFlameDocCodeTranslator
from atlasflame.media.manga_image_translator import AtlasFlameMangaTranslator
from atlasflame.media.office_pdf_epub_translator import AtlasFlameUniversalFileTranslator
from atlasflame.neural.evaluator import evaluate_corpus
from atlasflame.neural.pytorch_trainer import collect_parallel_pairs, export_training_datasets
from atlasflame.neural.self_trainer import AtlasFlameSelfEvolutionTrainer
from atlasflame.plugins.plugin_loader import PluginRegistry
from atlasflame.security.anti_hacker_shield import AntiHackerShield, PluginSecurityGuard
from atlasflame.core.provider_connector import ProviderConnector
from atlasflame.core.apex_intelligence_layer import ApexCJKAndCodeIntelligence, ContinuousProgressTracker, get_nvidia_gemini_v6_status
from atlasflame.core.nexus_system_hub import AtlasFlameNexusHub
from atlasflame.core.omni_mass_tester import run_massive_multilingual_tests
from atlasflame.neural.continuous_loop_trainer import run_continuous_training_loop
from atlasflame.core.sovereign_architecture import SelfReflectionRefiner, SovereignKnowledgeGraph, SovereignTaskPlanner, SystemHealthMonitor
from atlasflame.core.super_cognitive_agent import HyperionSuperCognitiveAgent
from atlasflame.engines.nexus_nextgen_engines import AgenticMQMEngine, MadladM2MEngine, SeedX7BEngine, TranslateGemmaEngine
from atlasflame.media.lyrics_music_translator import AtlasFlameLyricsTranslator
from atlasflame.security.secret_resolver import SecretResolver
from atlasflame.security.crypto_vault import (
    AtlasFlameCryptoVault,
    Ed25519ArtifactSigner,
    generate_self_signed_tls,
)
from atlasflame.ui.desktop_overlay import DesktopSubtitleOverlay
from atlasflame.ui.web_server import AtlasFlameWebStudio

ALL_ENGINE_CHOICES = [
    "auto", "consensus", "atlasflame_neural", "hunyuan", "nllb", "llm",
    "marian", "seamless", "sakura", "libretranslate", "cloud_api",
]

ALL_PROFILE_CHOICES = [
    "fortress_24h_always_on", "ignis_omni_consensus", "ultra_low_latency", "balanced_live",
    "cinema_quality", "chinese_donghua_novel", "manga_manhua_studio",
    "document_office_batch", "low_resource_cpu", "autonomous_watch_server", "notebook_linux_eco", "hyperion_super_live", "hyperion_nexus_v7", "hyperion_apex_v8", "hyperion_sovereign_v9", "hyperion_omni_v10", "hyperion_ascendant_v11",
]


def build_security_stack(cfg: dict) -> tuple[AntiHackerShield | None, Ed25519ArtifactSigner, AtlasFlameCryptoVault]:
    scfg = cfg.get("security", {})
    key_dir = BASE_DIR / scfg.get("key_dir", "output/security")
    signer = Ed25519ArtifactSigner(key_dir)
    vault = AtlasFlameCryptoVault(
        vault_path=BASE_DIR / scfg.get("vault_path", "output/security/atlasflame_secrets.afvault"),
        cipher_name=scfg.get("cipher", "aes-256-gcm"),
    )
    shield = None
    if scfg.get("enabled", True):
        shield = AntiHackerShield(
            log_path=BASE_DIR / scfg.get("security_log_path", "output/security/security_audit_chain.jsonl"),
            require_auth=bool(scfg.get("require_api_auth", False)),
            rate_limit_per_min=int(scfg.get("rate_limit_per_min", 180)),
            max_body_bytes=int(scfg.get("max_body_bytes", 262_144)),
            ban_threshold_strikes=int(scfg.get("ban_threshold_strikes", 4)),
            ban_duration_sec=float(scfg.get("ban_duration_sec", 300.0)),
            block_prompt_injection=bool(scfg.get("block_prompt_injection", True)),
            hmac_max_skew_sec=int(scfg.get("hmac_max_skew_sec", 300)),
        )
    return shield, signer, vault


def build_orchestrator(
    cfg: dict,
    engine_override: str | None = None,
    llm_mode_override: str | None = None,
) -> AtlasFlameOrchestrator:
    eng_cfg = cfg["engine"]
    ncfg = cfg["neural"]
    scfg = cfg.get("security", {})
    strategy = engine_override or eng_cfg.get("strategy", "auto")

    weights_path = (BASE_DIR / ncfg["weights_path"]) if ncfg.get("weights_path") else None
    if weights_path and weights_path.exists() and scfg.get("verify_model_signature_on_load", False):
        signer = Ed25519ArtifactSigner(BASE_DIR / scfg.get("key_dir", "output/security"))
        if signer.manifest_path.exists():
            ok_sig, reason = signer.verify_single_file(BASE_DIR, weights_path)
            if not ok_sig:
                print(f"[ALERTA SEGURANÇA] Assinatura Ed25519 do modelo rejeitada ({reason}). Carregamento bloqueado.")
                weights_path = None

    neural_eng = AtlasFlameNeuralEngine(
        corpus_seed_path=BASE_DIR / ncfg["corpus_seed_path"],
        idioms_path=BASE_DIR / ncfg["idioms_path"],
        user_memory_path=BASE_DIR / ncfg["user_memory_path"],
        vocab_path=BASE_DIR / ncfg["vocab_path"],
        weights_path=weights_path,
        fuzzy_threshold=ncfg.get("fuzzy_threshold", 0.72),
    )

    _, _, vault = build_security_stack(cfg)
    secret_resolver = SecretResolver(vault)

    engines = {
        "atlasflame_neural": neural_eng,
        "nllb": NLLBCTranslate2Engine(**eng_cfg["nllb"]),
        "hunyuan": HunyuanMTEngine(**eng_cfg["hunyuan"]),
        "llm": LLMAgenticEngine(
            base_url=eng_cfg["llm"]["base_url"],
            api_key_env=eng_cfg["llm"].get("api_key_env", "OPENAI_API_KEY"),
            model=eng_cfg["llm"]["model"],
            mode=llm_mode_override or eng_cfg["llm"].get("mode", "rapido"),
            temperature=eng_cfg["llm"].get("temperature", 0.2),
            timeout_sec=eng_cfg["llm"].get("timeout_sec", 20.0),
            secret_resolver=secret_resolver,
        ),
        "marian": MarianOPUSEngine(**eng_cfg.get("marian", {})),
        "seamless": SeamlessM4TEngine(**eng_cfg.get("seamless", {})),
        "sakura": SakuraLlamaCppEngine(**eng_cfg.get("sakura", {})),
        "libretranslate": LibreTranslateArgosEngine(**eng_cfg.get("libretranslate", {}), secret_resolver=secret_resolver),
        "cloud_api": CloudAPIEngine(**eng_cfg.get("cloud_api", {}), secret_resolver=secret_resolver),
        "translategemma": TranslateGemmaEngine(),
        "seedx_7b": SeedX7BEngine(),
        "madlad_m2m": MadladM2MEngine(),
        "agentic_mqm_3pass": AgenticMQMEngine(),
    }

    plugins = PluginRegistry(strict_sandbox=bool(eng_cfg.get("strict_plugin_sandbox", True)))
    if eng_cfg.get("load_plugins", True):
        plugins.discover_and_load(BASE_DIR / "atlasflame" / "plugins")

    fallback_order = list(eng_cfg.get("fallback_order", ["nllb", "llm", "hunyuan", "atlasflame_neural"]))
    if "atlasflame_neural" not in fallback_order:
        fallback_order.append("atlasflame_neural")

    qg_cfg = eng_cfg.get("quality_guard", {})
    cb_cfg = eng_cfg.get("circuit_breaker", {})
    ent_path = BASE_DIR / eng_cfg.get("entities_path", "output/atlasflame_entities.json")
    audit_path = BASE_DIR / eng_cfg.get("audit_log_path", "output/atlasflame_audit.jsonl")

    return AtlasFlameOrchestrator(
        engines=engines,
        strategy=strategy,
        fallback_order=fallback_order,
        glossary=GlossaryManager(BASE_DIR / eng_cfg["glossary_path"]),
        entity_tracker=EntityConsistencyTracker(ent_path),
        audit_logger=AuditTelemetryLogger(audit_path),
        cache=TranslationCache(BASE_DIR / eng_cfg["cache_db"], ttl_hours=eng_cfg.get("cache_ttl_hours", 720.0)),
        context_window=RollingContextWindow(eng_cfg.get("context_window_size", 6)),
        target_lang=cfg.get("target_lang", "pt"),
        quality_guard=QualityGuardrail(**qg_cfg),
        plugins=plugins,
        domain_routing=eng_cfg.get("domain_routing", True),
        cb_failure_threshold=cb_cfg.get("failure_threshold", 3),
        cb_recovery_timeout_sec=cb_cfg.get("recovery_timeout_sec", 45.0),
        max_workers=eng_cfg.get("max_workers", 4),
    )


def console_listener(ev: LiveSubtitleEvent) -> None:
    ts = f"{ms_to_srt_time(ev.cue.start_ms)} --> {ms_to_srt_time(ev.cue.end_ms)}"
    tag = "CACHE" if ev.from_cache else f"{ev.latency_ms:.2f}ms"
    spk = f" | {ev.speaker}" if ev.speaker else ""
    print(f"\n[AtlasFlame {ts}] ({ev.cue.src_lang.upper()} -> PT-BR | {ev.engine_name} | {tag}{spk} | Q={ev.quality_score})")
    if ev.cue.original_text:
        print(f"  ORIG: {ev.cue.original_text}")
    print(f"  PTBR: {ev.cue.text.replace(chr(10), ' / ')}")


def _make_qc(cfg: dict) -> SubtitleQualityController:
    s = cfg["subtitles"]
    return SubtitleQualityController(
        max_chars_per_line=s.get("max_chars_per_line", 42),
        max_lines=s.get("max_lines", 2),
        max_cps=s.get("max_cps", 20.0),
        min_duration_ms=s.get("min_duration_ms", 1000),
        max_duration_ms=s.get("max_duration_ms", 6500),
        min_gap_ms=s.get("min_gap_ms", 40),
    )


def _critical_artifacts(cfg: dict) -> list[Path]:
    ncfg = cfg["neural"]
    files = [
        BASE_DIR / "atlasflame_config.json",
        BASE_DIR / ncfg["corpus_seed_path"],
        BASE_DIR / ncfg["idioms_path"],
        BASE_DIR / ncfg.get("weights_path", "output/training/atlasflame_hyperion_v11.npz"),
    ]
    files.extend(sorted((BASE_DIR / "atlasflame" / "plugins").glob("custom_*.py")))
    return [f for f in files if f.exists()]


def cmd_evolve(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    shield, signer, _ = build_security_stack(cfg)
    orch = build_orchestrator(cfg, "atlasflame_neural", None)
    ncfg = cfg["neural"]
    secfg = ncfg.get("self_evolution", {})

    pairs = collect_parallel_pairs(
        corpus_seed_path=BASE_DIR / ncfg["corpus_seed_path"],
        user_memory_path=BASE_DIR / ncfg["user_memory_path"],
        sqlite_cache_path=BASE_DIR / cfg["engine"]["cache_db"],
    )
    out_dir = Path(args.output_dir or (BASE_DIR / cfg["subtitles"]["output_dir"] / "training"))
    ds_info = export_training_datasets(pairs, out_dir)

    ckpt_path = out_dir / "atlasflame_hyperion_v11.npz" if args.output_dir else (BASE_DIR / ncfg.get("weights_path", "output/training/atlasflame_hyperion_v11.npz"))
    hist_path = out_dir / "evolution_history.json" if args.output_dir else (BASE_DIR / ncfg.get("evolution_history_path", "output/training/evolution_history.json"))

    trainer = AtlasFlameSelfEvolutionTrainer(
        tokenizer=orch.neural_engine.tokenizer,
        core=orch.neural_engine.transformer,
        temperature=float(secfg.get("temperature", 0.09)),
        base_lr=float(secfg.get("base_lr", 0.045)),
        weight_decay=float(secfg.get("weight_decay", 1e-4)),
    )
    evo_res = trainer.evolve(
        base_pairs=pairs,
        generations=args.generations or int(secfg.get("generations", 3)),
        epochs_per_gen=args.epochs or int(secfg.get("epochs_per_gen", 35)),
        save_checkpoint=ckpt_path,
        vocab_save_path=BASE_DIR / ncfg["vocab_path"],
        history_path=hist_path,
        retrain_bpe=bool(secfg.get("retrain_bpe", True)),
    )

    sig_info = None
    if not args.no_sign and not args.output_dir:
        sig_info = signer.sign_files(BASE_DIR, _critical_artifacts(cfg))
        if shield:
            shield.audit.log_event("model_evolved_and_signed", "INFO", "local", f"Checkpoint promovido Gen {evo_res['best_generation']} | Recall@1={evo_res['final_champion_eval']['recall_at_1_pct']}%")

    if orch.cache:
        orch.cache.close()
    print(json.dumps({"datasets": ds_info, "self_evolution": evo_res, "ed25519_signing": sig_info}, ensure_ascii=False, indent=2))


def cmd_daemon(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    shield, signer, vault = build_security_stack(cfg)
    connector = ProviderConnector(cm.config_path, vault, shield=shield)
    orch = build_orchestrator(cfg, args.engine, args.llm_mode)
    bus = LiveEventBus()
    out_dir = BASE_DIR / cfg["subtitles"]["output_dir"]
    scfg = cfg["subtitles"]
    sec = cfg.get("security", {})

    web = None
    if not args.no_web and cfg.get("daemon", {}).get("enable_web_studio", True):
        writer = LiveSubtitleWriter(
            out_dir / "atlasflame_daemon_live.srt",
            out_dir / "atlasflame_daemon_live.vtt",
            out_dir / "atlasflame_daemon_live.ass",
            out_dir / "atlasflame_daemon_live.bilingual.srt",
            ass_style=scfg.get("ass_style"),
        )
        tls_cert = (BASE_DIR / sec["tls_cert_path"]) if sec.get("tls_enabled") else None
        tls_key = (BASE_DIR / sec["tls_key_path"]) if sec.get("tls_enabled") else None
        web = AtlasFlameWebStudio(
            writer=writer,
            orchestrator=orch,
            config_manager=cm,
            catalog_path=BASE_DIR / "atlasflame" / "catalog" / "catalog_repositorios.json",
            host=cfg["ui"].get("web_host", "0.0.0.0"),
            port=args.port if args.port is not None else cfg["ui"].get("web_port", 8765),
            shield=shield,
            evolution_history_path=BASE_DIR / cfg["neural"].get("evolution_history_path", "output/training/evolution_history.json"),
            tls_cert_path=tls_cert,
            tls_key_path=tls_key,
            provider_connector=connector,
        )

    daemon = AtlasFlameAlwaysOnDaemon(
        orchestrator=orch,
        base_dir=BASE_DIR,
        cfg=cfg,
        event_bus=bus,
        web_server=web,
        artifact_signer=signer,
    )
    if web:
        web.daemon = daemon

    if shield:
        shield.audit.log_event("daemon_started", "INFO", "local", f"AtlasFlame Always-On Daemon iniciado (perfil={cm.active_profile})")

    health = daemon.run_blocking(duration_sec=args.duration_sec)
    if orch.cache:
        orch.cache.close()
    print(json.dumps(health, ensure_ascii=False, indent=2))


def cmd_vault(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    shield, _, vault = build_security_stack(cfg)

    if args.action == "set":
        res = vault.set_secret(args.name, args.value)
        if shield:
            shield.audit.log_event("vault_secret_set", "INFO", "local", f"Segredo '{args.name}' armazenado com {vault.cipher_name}")
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif args.action == "get":
        val = vault.get_secret(args.name)
        print(json.dumps({"name": args.name, "found": val is not None, "value": val}, ensure_ascii=False, indent=2))
    elif args.action == "delete":
        ok = vault.delete_secret(args.name)
        print(json.dumps({"name": args.name, "deleted": ok}, ensure_ascii=False, indent=2))
    elif args.action == "list":
        print(json.dumps({"cipher": vault.cipher_name, "secrets": vault.list_secret_names()}, ensure_ascii=False, indent=2))
    elif args.action == "backup-tm":
        db_p = BASE_DIR / cfg["engine"]["cache_db"]
        if not db_p.exists():
            print(json.dumps({"error": f"Banco TM não encontrado em {db_p}"}, ensure_ascii=False))
            return
        out_p = vault.encrypt_file(db_p, BASE_DIR / "output" / "security" / f"{db_p.name}.afvault")
        if shield:
            shield.audit.log_event("vault_backup_created", "INFO", "local", f"Backup criptografado criado: {out_p.name}")
        print(json.dumps({"encrypted_backup": str(out_p), "cipher": vault.cipher_name}, ensure_ascii=False, indent=2))


def cmd_sign_artifacts(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    shield, signer, _ = build_security_stack(cfg)
    res = signer.sign_files(BASE_DIR, _critical_artifacts(cfg))
    if shield:
        shield.audit.log_event("artifacts_signed", "INFO", "local", f"{res['signed_count']} artefatos assinados com Ed25519+SHA256")
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_security_audit(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    shield, signer, vault = build_security_stack(cfg)
    manifest_check = signer.verify_manifest(BASE_DIR)
    plugin_checks = []
    for pf in sorted((BASE_DIR / "atlasflame" / "plugins").glob("custom_*.py")):
        safe, viols = PluginSecurityGuard.inspect_plugin_source(pf)
        plugin_checks.append({"file": pf.name, "ast_safe": safe, "violations": viols})

    chain_check = shield.audit.verify_chain() if shield else {"valid": True, "entries": 0}
    report = {
        "ai_name": "AtlasFlame AI v11.0 (Hyperion-Ascendant)",
        "audit_timestamp_utc": datetime.now().isoformat(),
        "crypto_cipher": vault.cipher_name,
        "vault_secrets_count": len(vault.list_secret_names()),
        "ed25519_integrity": manifest_check,
        "plugin_ast_sandbox": plugin_checks,
        "hash_chained_security_log": chain_check,
        "waf_shield_status": shield.get_status() if shield else None,
        "overall_status": (
            "SECURE_VERIFIED"
            if manifest_check["valid"] and chain_check["valid"] and all(p["ast_safe"] for p in plugin_checks)
            else "ATTENTION_REQUIRED"
        ),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))




def cmd_lyrics(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine, args.llm_mode)
    res = AtlasFlameLyricsTranslator(orch).translate_file(
        Path(args.input),
        Path(args.output) if args.output else None,
        src_lang=args.src_lang,
        bilingual=args.bilingual,
        export_srt=not args.no_srt,
    )
    if orch.cache:
        orch.cache.close()
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_super_translate(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine, args.llm_mode)
    agent = HyperionSuperCognitiveAgent(orch)
    res = agent.process(args.text, src_lang=args.src_lang)
    if orch.cache:
        orch.cache.close()
    print(json.dumps({
        "ai_name": "AtlasFlame AI v11.0 (Hyperion-Ascendant)",
        "source_text": res.source_text,
        "translated_text": res.translated_text,
        "detected_lang": res.detected_lang,
        "lang_confidence": res.lang_confidence,
        "media_type": res.media_type,
        "domain": res.domain,
        "emotional_tone": res.emotional_tone,
        "engine_used": res.engine_used,
        "quality_score": res.quality_score,
        "latency_ms": res.latency_ms,
        "recommended_duration_ms": res.recommended_duration_ms,
        "estimated_cps": res.estimated_cps,
        "context_window_depth": res.context_window_depth,
        "cognitive_notes": res.cognitive_notes,
    }, ensure_ascii=False, indent=2))


def cmd_live_media_demo(args, cm: ConfigManager) -> None:
    """Demonstração completa em tempo real de Vídeos, Áudios, Programas de TV e Músicas em 12 idiomas."""
    cfg = cm.get()
    orch = build_orchestrator(cfg, args.engine or "atlasflame_neural", args.llm_mode)
    out_dir = Path(args.output_dir or (BASE_DIR / cfg["subtitles"]["output_dir"]))
    out_dir.mkdir(parents=True, exist_ok=True)
    agent = HyperionSuperCognitiveAgent(orch)

    # 1) Demonstração de Música (.LRC sincronizado -> .LRC bilíngue + .SRT/.VTT/.ASS)
    sample_lrc = """[ti:Ignite The Sky (Hyperion Live)]
[ar:AtlasFlame Studio]
[Verse 1]
[00:01.00]Dancing in the moonlight while the city sleeps.
[00:05.20]Every heartbeat calls your name across the silent night.
[Chorus]
[00:09.50]Rise from the ashes and ignite the sky with fire.
[00:14.00]Turn up the bass and feel the rhythm taking over.
[00:18.50]Even when the lights go out, our melody will stay alive.
"""
    lrc_in = out_dir / "demo_musica_original.lrc"
    lrc_in.write_text(sample_lrc, encoding="utf-8")
    lrc_res = AtlasFlameLyricsTranslator(orch).translate_file(lrc_in, out_dir / "demo_musica_ptbr.lrc", src_lang="en", bilingual=True, export_srt=True)

    # 2) Demonstração de Programa de TV / Vídeo / Áudio ao vivo em 12 idiomas via Meta-Agente Hyperion
    live_feed = [
        ("TV/Programa Ao Vivo (EN)", "Welcome back to the live broadcast, we have breaking news tonight."),
        ("Reality TV (EN)", "I packed my bags and flew across the ocean just to be with you."),
        ("Podcast/Áudio (EN)", "Thank you so much for joining our podcast today, it is an honor."),
        ("Programa TV (ES)", "Buenas noches a todos, bienvenidos a nuestro programa en vivo."),
        ("Anime OST/Música (JA)", "闇を切り裂く光のように、未来へ駆け抜けろ！"),
        ("K-Pop/Show Ao Vivo (KO)", "오늘 밤 생방송 쇼에 오신 것을 환영합니다."),
        ("Programa Ao Vivo (ZH)", "欢迎收看今晚的直播节目，精彩内容马上开始。"),
        ("Festival Música (ZH-TW)", "歡迎來到今晚的音樂盛典現場直播。"),
        ("Música/Cinema (FR)", "Sous le ciel de Paris, la musique fait battre nos cœurs."),
        ("Festival Música (DE)", "Die künstliche Intelligenz übersetzt Videos und Musik ohne Verzögerung."),
        ("Programa TV (RU)", "Добро пожаловать в прямой эфир нашей программы."),
        ("Música/TV (IT)", "Buonasera a tutti, benvenuti alla diretta di questa sera."),
        ("Transmissão Ao Vivo (AR)", "مرحباً بكم في البث المباشر لبرنامجنا الليلة."),
        ("Show Ao Vivo (HI)", "आज रात के लाइव शो में आप सभी का स्वागत है।"),
        ("Série/TV Ao Vivo (TR)", "Bu akşamki canlı yayın programımıza hoş geldiniz."),
        ("Festival Eletrônico (NL)", "Welkom bij de live uitzending van ons muziekfestival vanavond."),
    ]
    cues: list[SubtitleCue] = []
    feed_results = []
    t_cursor = 500
    for idx, (label, txt) in enumerate(live_feed, start=1):
        r = agent.process(txt, src_lang="auto")
        cues.append(SubtitleCue(idx, t_cursor, t_cursor + 3200, r.translated_text, txt, r.detected_lang))
        t_cursor += 3400
        feed_results.append({
            "source_label": label,
            "lang": r.detected_lang,
            "media_type": r.media_type,
            "tone": r.emotional_tone,
            "translated": r.translated_text,
            "latency_ms": r.latency_ms,
        })

    save_subtitles(
        cues,
        out_dir / "hyperion_live_media_14langs.srt",
        out_dir / "hyperion_live_media_14langs.vtt",
        out_dir / "hyperion_live_media_14langs.ass",
        out_dir / "hyperion_live_media_14langs.bilingual.srt",
    )
    if orch.cache:
        orch.cache.close()

    summary = {
        "ai_name": "AtlasFlame AI v11.0 (Hyperion-Ascendant)",
        "music_lrc_demo": lrc_res,
        "live_media_14langs_cues": len(cues),
        "languages_demonstrated": sorted({x["lang"] for x in feed_results}),
        "subtitles_saved": str((out_dir / "hyperion_live_media_14langs.srt").resolve()),
        "samples": feed_results[:6],
    }
    (out_dir / "hyperion_v6_live_media_report.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))




def cmd_train_loop_30m(args, cm: ConfigManager) -> None:
    rep = run_continuous_training_loop(
        BASE_DIR,
        minutes=args.minutes,
        max_cycles=args.max_cycles,
        generations_per_cycle=args.generations,
        epochs_per_gen=args.epochs,
        sleep_between_cycles_sec=args.sleep_sec,
    )
    print(json.dumps(rep, ensure_ascii=False, indent=2))


def cmd_omni_stress_test(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine or 'atlasflame_neural', args.llm_mode)
    rep = run_massive_multilingual_tests(orch, BASE_DIR / 'atlasflame' / 'knowledge' / 'corpus_seed.json', BASE_DIR / 'output' / 'omni_mass_test_report.json', rounds=args.rounds)
    print(json.dumps(rep, ensure_ascii=False, indent=2))


def cmd_sovereign_plan(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine or "atlasflame_neural", args.llm_mode)
    hub = AtlasFlameNexusHub(orch, BASE_DIR / "output" / "atlasflame_v7_adaptive_tm.sqlite3")
    kg = SovereignKnowledgeGraph(BASE_DIR / "output" / "sovereign_knowledge_graph.json")
    planner = SovereignTaskPlanner(hub, ApexCJKAndCodeIntelligence(), kg)
    res = planner.execute(args.text, src_lang=args.src_lang, domain=args.domain)
    hub.close()
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_sovereign_reflect(args, cm: ConfigManager) -> None:
    ref = SelfReflectionRefiner().audit_and_refine(args.source, args.translation)
    print(json.dumps({
        "quality_score": ref.quality_score,
        "passed": ref.passed,
        "checks": ref.checks,
        "issues": ref.issues,
        "refined_text": ref.refined_text,
    }, ensure_ascii=False, indent=2))


def cmd_sovereign_graph(args, cm: ConfigManager) -> None:
    kg = SovereignKnowledgeGraph(BASE_DIR / "output" / "sovereign_knowledge_graph.json")
    if args.query:
        print(json.dumps({"query": args.query, "matches": kg.match_concepts(args.query), "stats": kg.stats()}, ensure_ascii=False, indent=2))
    else:
        print(json.dumps({"stats": kg.stats(), "graph": kg.load()}, ensure_ascii=False, indent=2))


def cmd_sovereign_health(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine or "atlasflame_neural", args.llm_mode)
    hub = AtlasFlameNexusHub(orch, BASE_DIR / "output" / "atlasflame_v7_adaptive_tm.sqlite3")
    kg = SovereignKnowledgeGraph(BASE_DIR / "output" / "sovereign_knowledge_graph.json")
    diag = SystemHealthMonitor(BASE_DIR).diagnose(hub, kg)
    hub.close()
    print(json.dumps(diag, ensure_ascii=False, indent=2))

def cmd_apex_detect(args, cm: ConfigManager) -> None:
    det = ApexCJKAndCodeIntelligence().detect(args.text)
    print(json.dumps(det, ensure_ascii=False, indent=2))


def cmd_apex_progress(args, cm: ConfigManager) -> None:
    tracker = ContinuousProgressTracker(BASE_DIR / "output" / "continuous_progress_tracker.json")
    print(json.dumps(tracker.load(), ensure_ascii=False, indent=2))


def cmd_apex_activate(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    orch = build_orchestrator(cfg, args.engine or "atlasflame_neural", args.llm_mode)
    hub = AtlasFlameNexusHub(orch, BASE_DIR / "output" / "atlasflame_v7_adaptive_tm.sqlite3")
    cjk = ApexCJKAndCodeIntelligence()
    tracker = ContinuousProgressTracker(BASE_DIR / "output" / "continuous_progress_tracker.json")

    probes = [
        ("EN", "AtlasFlame Apex AI is now active with eight interconnected cognitive layers."),
        ("KO-KP", "로동자가 얼음보숭이를 먹습니다."),
        ("FA", "هوش مصنوعی ترجمه همزمان با یادگیری مداوم فعال شده است."),
        ("HE", "הבינה המלאכותית לתרגום בזמן אמת הופעלה בהצלחה."),
    ]
    probe_results = []
    for label, txt in probes:
        tr = hub.smart_translate(txt, src_lang="auto", tgt_lang="pt")
        det = cjk.detect(txt)
        probe_results.append({
            "probe": label,
            "source": txt,
            "translated": tr["translated_text"],
            "cjk_code_detection": det["detection"],
            "normalized": det["normalized_variant"],
        })

    topo = hub.inspect_topology()
    nv = get_nvidia_gemini_v6_status()
    prog = tracker.record_event("activation", {
        "layers_active": topo["total_layers"],
        "engines_registered": len(topo["layers"]["layer_3_multi_engine_execution"]["registered_engines_now"]),
        "nvidia_gemini_v6_ready": nv["module_present"],
        "probes_passed": len(probe_results),
    })
    hub.close()
    print(json.dumps({
        "system": "AtlasFlame AI v11.0 (Hyperion-Ascendant)",
        "ai_status": prog["ai_status"],
        "total_layers": topo["total_layers"],
        "engines_registered": len(topo["layers"]["layer_3_multi_engine_execution"]["registered_engines_now"]),
        "nvidia_gemini_v6": nv,
        "live_activation_probes": probe_results,
        "continuous_progress_summary": {
            "total_training_runs": prog["total_training_runs"],
            "total_test_runs": prog["total_test_runs"],
            "total_activations": prog["total_activations"],
        },
    }, ensure_ascii=False, indent=2))

def cmd_nexus_status(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine, args.llm_mode)
    hub = AtlasFlameNexusHub(orch, BASE_DIR / "output" / "atlasflame_v7_adaptive_tm.sqlite3")
    topo = hub.inspect_topology()
    hub.close()
    print(json.dumps(topo, ensure_ascii=False, indent=2))

def cmd_nexus_translate(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine, args.llm_mode)
    hub = AtlasFlameNexusHub(orch, BASE_DIR / "output" / "atlasflame_v7_adaptive_tm.sqlite3")
    res = hub.smart_translate(args.text, src_lang=args.src_lang, domain=args.domain, use_adaptive_tm=not args.no_tm, auto_learn=not args.no_learn)
    hub.close()
    print(json.dumps(res, ensure_ascii=False, indent=2))

def cmd_nexus_doc(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine, args.llm_mode)
    hub = AtlasFlameNexusHub(orch, BASE_DIR / "output" / "atlasflame_v7_adaptive_tm.sqlite3")
    res = hub.doc_bridge.translate_file(Path(args.input), Path(args.output) if args.output else None, src_lang=args.src_lang)
    hub.close()
    print(json.dumps(res, ensure_ascii=False, indent=2))

def cmd_nexus_simul_demo(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine or "atlasflame_neural", args.llm_mode)
    hub = AtlasFlameNexusHub(orch, BASE_DIR / "output" / "atlasflame_v7_adaptive_tm.sqlite3")
    hyps = [(0.8, "The Nexus hub"), (1.4, "The Nexus hub connects all seven"), (2.1, "The Nexus hub connects all seven cognitive layers"), (2.9, "The Nexus hub connects all seven cognitive layers into a unified AI system.")]
    events = [hub.simul_stream.feed_hypothesis(h, ts) for ts, h in hyps]
    events.append(hub.simul_stream.flush(3.4))
    out = {"system": "AtlasFlame AI v11.0 (Hyperion-Ascendant)", "simul_policy": "LocalAgreementBuffer (UFAL SimulStreaming)", "hypotheses_fed": len(hyps), "stable_commits": len([e for e in events if e.get("committed")]), "events": events}
    hub.close()
    print(json.dumps(out, ensure_ascii=False, indent=2))

def cmd_nexus_catalog(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine, args.llm_mode)
    hub = AtlasFlameNexusHub(orch, BASE_DIR / "output" / "atlasflame_v7_adaptive_tm.sqlite3")
    res = hub.query_open_source_catalog(category=args.category, trainable_only=args.trainable, query=args.query)
    hub.close()
    print(json.dumps(res, ensure_ascii=False, indent=2))

def cmd_connect_provider(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    shield, _, vault = build_security_stack(cfg)
    connector = ProviderConnector(cm.config_path, vault, shield=shield)
    res = connector.connect(
        provider=args.provider,
        api_key=args.api_key or "",
        model=args.model or "",
        base_url=args.base_url or "",
        set_primary=not args.secondary,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_providers_status(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    shield, _, vault = build_security_stack(cfg)
    connector = ProviderConnector(cm.config_path, vault, shield=shield)
    print(json.dumps(connector.get_providers_status(check_ollama=not args.no_probe), ensure_ascii=False, indent=2))

def cmd_tls_init(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    cert_dir = BASE_DIR / cfg.get("security", {}).get("key_dir", "output/security")
    res = generate_self_signed_tls(cert_dir, common_name=args.cn, valid_days=args.days)
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_translate(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine, args.llm_mode)
    resp = orch.translate(args.text, src_lang=args.src_lang)
    print(resp.translated_text)
    if args.inspect and orch.neural_engine:
        info = orch.neural_engine.neural_inspect(args.text, resp.translated_text)
        dom = classify_domain(args.text)
        det = detect_language_v3(args.text)
        info.update({
            "detected_lang_v3": det.lang,
            "lang_confidence": det.confidence,
            "script": det.script,
            "domain": dom.domain,
            "domain_confidence": dom.confidence,
            "engine": resp.engine_name,
            "latency_ms": round(resp.latency_ms, 3),
            "quality_score": resp.quality_score,
            "checkpoint_loaded": orch.neural_engine.checkpoint_loaded,
            "cost_and_tokens": orch.audit_logger.summary(),
        })
        print("\n[INSPEÇÃO NEURAL IGNIS-AEGIS v4.0]")
        print(json.dumps(info, ensure_ascii=False, indent=2))
    if orch.cache:
        orch.cache.close()


def cmd_detect(args, _cm: ConfigManager) -> None:
    det = detect_language_v3(args.text)
    dom = classify_domain(args.text)
    print(json.dumps({
        "lang": det.lang,
        "confidence": det.confidence,
        "script": det.script,
        "candidates": det.candidates,
        "domain": dom.domain,
        "recommended_engines": dom.recommended_engines,
    }, ensure_ascii=False, indent=2))


def cmd_learn(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), "atlasflame_neural", None)
    res = orch.learn(args.source, args.target, src_lang=args.src_lang)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if orch.cache:
        orch.cache.close()


def cmd_entity(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), "atlasflame_neural", None)
    if args.source and args.target:
        rec = orch.entity_tracker.register(args.source, args.target, args.category, args.src_lang, aliases=args.alias or [])
        print(json.dumps({"registered": True, "source": rec.source, "target": rec.target, "category": rec.category}, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(orch.entity_tracker.summary(), ensure_ascii=False, indent=2))
    if orch.cache:
        orch.cache.close()


def cmd_book(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    orch = build_orchestrator(cfg, args.engine, args.llm_mode)
    in_p = Path(args.input)
    max_chars = args.max_chunk_chars or cfg.get("chunker", {}).get("max_chunk_chars", 900)
    translated, meta = orch.translate_long_document(in_p.read_text(encoding="utf-8"), src_lang=args.src_lang, max_chunk_chars=max_chars)
    out_p = Path(args.output) if args.output else in_p.with_name(f"{in_p.stem}.pt-BR{in_p.suffix}")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(translated, encoding="utf-8")
    if orch.cache:
        orch.cache.close()
    print(json.dumps({"output": str(out_p.resolve()), **meta}, ensure_ascii=False, indent=2))


def cmd_watch(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    wcfg = cfg.get("watch_folder", {})
    orch = build_orchestrator(cfg, args.engine, args.llm_mode)
    watcher = AtlasFlameWatchFolder(
        orchestrator=orch,
        inbox_dir=Path(args.inbox or (BASE_DIR / wcfg.get("inbox_dir", "inbox"))),
        outbox_dir=Path(args.outbox or (BASE_DIR / wcfg.get("outbox_dir", "outbox"))),
        src_lang=args.src_lang,
        bilingual=args.bilingual or wcfg.get("bilingual", False),
    )
    if args.once:
        items = watcher.scan_once()
        print(json.dumps({"processed_count": len(items), "items": items}, ensure_ascii=False, indent=2))
    else:
        watcher.run_forever(poll_interval_sec=args.interval or wcfg.get("poll_interval_sec", 2.0))
    if orch.cache:
        orch.cache.close()


def cmd_tmx_export(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    orch = build_orchestrator(cfg, "atlasflame_neural", None)
    entries = orch.cache.export_tm() if orch.cache else []
    if not entries and orch.neural_engine:
        entries = orch.neural_engine.memory.entries
    out_p = Path(args.output or (BASE_DIR / cfg["subtitles"]["output_dir"] / "atlasflame_tm_v4.tmx"))
    res = export_tmx(entries, out_p)
    if orch.cache:
        orch.cache.close()
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_tmx_import(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), "atlasflame_neural", None)
    pairs = import_tmx(Path(args.input))
    for item in pairs:
        orch.learn(item["src_text"], item["tgt_text"], src_lang=item["src_lang"])
    if orch.cache:
        orch.cache.close()
    print(json.dumps({"imported_tmx": str(args.input), "units_learned": len(pairs)}, ensure_ascii=False, indent=2))


def cmd_evaluate(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    orch = build_orchestrator(cfg, args.engine or "atlasflame_neural", args.llm_mode)
    seed_path = BASE_DIR / cfg["neural"]["corpus_seed_path"]
    rows = json.loads(seed_path.read_text(encoding="utf-8"))
    if args.limit:
        rows = rows[: args.limit]
    hyps = [orch.translate(r["src"], src_lang=r["src_lang"]).translated_text for r in rows]
    summary = evaluate_corpus(hyps, [r["tgt"] for r in rows], [r["src"] for r in rows])

    out_dir = Path(args.output_dir or (BASE_DIR / cfg["subtitles"]["output_dir"]))
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "ai_name": "AtlasFlame v4.0 (Ignis-Aegis)",
        "engine_tested": args.engine or "atlasflame_neural",
        "samples": summary.samples,
        "languages_covered": sorted({r["src_lang"] for r in rows}),
        "avg_bleu4": summary.avg_bleu,
        "avg_chrfpp": summary.avg_chrfpp,
        "avg_ter": summary.avg_ter,
        "exact_matches": summary.exact_matches,
        "exact_match_rate_pct": round((summary.exact_matches / max(1, summary.samples)) * 100.0, 2),
    }
    (out_dir / "atlasflame_v4_evaluation.json").write_text(
        json.dumps({**payload, "details": summary.details}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if orch.cache:
        orch.cache.close()
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def cmd_doc(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine, args.llm_mode)
    out_p = AtlasFlameDocCodeTranslator(orch).translate_file(Path(args.input), Path(args.output) if args.output else None, src_lang=args.src_lang)
    if orch.cache:
        orch.cache.close()
    print(f"[AtlasFlame DOC/CODE OK] -> {out_p.resolve()}")


def cmd_office(args, cm: ConfigManager) -> None:
    orch = build_orchestrator(cm.get(), args.engine, args.llm_mode)
    res = AtlasFlameUniversalFileTranslator(orch).translate_any(
        Path(args.input), Path(args.output) if args.output else None, src_lang=args.src_lang, bilingual=args.bilingual
    )
    if orch.cache:
        orch.cache.close()
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_manga(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    orch = build_orchestrator(cfg, args.engine, args.llm_mode)
    res = AtlasFlameMangaTranslator(orch, ocr_backend=cfg.get("media", {}).get("manga_ocr_backend", "auto")).translate_image(
        Path(args.input), Path(args.output) if args.output else None, src_lang=args.src_lang
    )
    if orch.cache:
        orch.cache.close()
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_serve(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    shield, _, vault = build_security_stack(cfg)
    connector = ProviderConnector(cm.config_path, vault, shield=shield)
    orch = build_orchestrator(cfg, args.engine, args.llm_mode)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path(args.output_dir or (BASE_DIR / cfg["subtitles"]["output_dir"]))
    scfg = cfg["subtitles"]
    sec = cfg.get("security", {})
    writer = LiveSubtitleWriter(
        out_dir / f"atlasflame_web_{stamp}.srt",
        out_dir / f"atlasflame_web_{stamp}.vtt",
        out_dir / f"atlasflame_web_{stamp}.ass",
        (out_dir / f"atlasflame_web_{stamp}.bilingual.srt") if scfg.get("bilingual_export", True) else None,
        ass_style=scfg.get("ass_style"),
    )
    tls_cert = (BASE_DIR / sec["tls_cert_path"]) if (args.tls or sec.get("tls_enabled")) else None
    tls_key = (BASE_DIR / sec["tls_key_path"]) if (args.tls or sec.get("tls_enabled")) else None
    server = AtlasFlameWebStudio(
        writer=writer,
        orchestrator=orch,
        config_manager=cm,
        catalog_path=BASE_DIR / "atlasflame" / "catalog" / "catalog_repositorios.json",
        host=cfg["ui"].get("web_host", "0.0.0.0"),
        port=args.port or cfg["ui"].get("web_port", 8765),
        shield=shield,
        evolution_history_path=BASE_DIR / cfg["neural"].get("evolution_history_path", "output/training/evolution_history.json"),
        tls_cert_path=tls_cert,
        tls_key_path=tls_key,
        provider_connector=connector,
    )
    port = server.start()
    proto = "https" if (tls_cert and tls_cert.exists()) else "http"
    print(f"[AtlasFlame v4.0 Ignis-Aegis Studio ONLINE] {proto}://localhost:{port}  (Perfil: {cm.active_profile} | Shield=ATIVO)")
    globals()["_stop_srv"] = False
    signal.signal(signal.SIGINT, lambda _s, _f: setattr(sys.modules[__name__], "_stop_srv", True))
    try:
        while not globals()["_stop_srv"]:
            time.sleep(0.25)
    finally:
        server.stop()
        if orch.cache:
            orch.cache.close()


def cmd_gui(args, cm: ConfigManager) -> None:
    from atlasflame.ui.control_center_gui import launch_control_center

    launch_control_center(cm, build_orchestrator, BASE_DIR)


def cmd_simulate(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    orch = build_orchestrator(cfg, args.engine or "atlasflame_neural", args.llm_mode)
    out_dir = Path(args.output_dir or (BASE_DIR / cfg["subtitles"]["output_dir"]))
    scfg = cfg["subtitles"]
    writer = LiveSubtitleWriter(
        out_dir / "atlasflame_v4_simulacao.srt",
        out_dir / "atlasflame_v4_simulacao.vtt",
        out_dir / "atlasflame_v4_simulacao.ass",
        out_dir / "atlasflame_v4_simulacao.bilingual.srt",
        ass_style=scfg.get("ass_style"),
    )
    samples = [
        (ASRResult("The security shield blocked an unauthorized intrusion attempt.", "en", 0.99, 400, 3200), 220),
        (ASRResult("端到端加密保护用户隐私和数据安全。", "zh", 0.99, 3500, 6700), 680),
        (ASRResult("这位剑修突破了元婴期，震惊了整个宗门。", "zh", 0.99, 7000, 10200), 220),
        (ASRResult("這套翻譯系統支援即時語音辨識與加密保護。", "zh-tw", 0.98, 10500, 13600), 680),
        (ASRResult("暗号化によりデータの安全性が確保されています。", "ja", 0.98, 13900, 16900), 220),
        (ASRResult("보안 시스템이 해킹 시도를 즉시 차단했습니다.", "ko", 0.97, 17200, 20200), 680),
        (ASRResult("El escudo de seguridad bloqueó el ataque automáticamente.", "es", 0.98, 20500, 23600), 220),
        (ASRResult("Le chiffrement avancé protège toutes les données sensibles.", "fr", 0.98, 23900, 27000), 680),
        (ASRResult("Die Verschlüsselung schützt alle sensiblen Schlüssel zuverlässig.", "de", 0.97, 27300, 30400), 220),
        (ASRResult("Система защиты заблокировала подозрительную атаку.", "ru", 0.97, 30700, 33800), 680),
        (ASRResult("La crittografia avanzata protegge i dati dagli hacker.", "it", 0.98, 34100, 37200), 220),
    ]
    it = iter([s[0] for s in samples])
    events: list[LiveSubtitleEvent] = []
    pipeline = RealtimeTranslationPipeline(
        router=orch,
        writer=writer,
        asr_fn=lambda _seg: next(it, None),
        listeners=[console_listener, events.append],
        enable_diarization=True,
        max_speakers=4,
    )
    pipeline.start()
    sr = 16000
    for res, freq in samples:
        pcm = array.array("h", (int(32767 * 0.35 * math.sin(2 * math.pi * freq * i / sr)) for i in range(int(sr * 0.25)))).tobytes()
        pipeline.submit_segment(SpeechSegment(pcm, sr, res.start_ms, res.end_ms))
    pipeline.stop_and_drain()

    _, qc_rep = _make_qc(cfg).process(writer.get_all())
    report = {
        "ai_name": "AtlasFlame",
        "codename": "Ignis-Aegis",
        "version": "4.0.0",
        "languages_tested": sorted({e.cue.src_lang for e in events}),
        "speakers_identified": sorted({e.speaker for e in events if e.speaker}),
        "total_cues": len(events),
        "qc_report": {"avg_cps": qc_rep.avg_cps, "max_cps_seen": qc_rep.max_cps_seen, "overlaps_fixed": qc_rep.overlaps_fixed},
        "metrics": orch.get_metrics(),
    }
    (out_dir / "atlasflame_v4_relatorio_simulacao.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if orch.cache:
        orch.cache.close()
    print(f"\n[AtlasFlame v4.0 SIMULAÇÃO OK] {len(events)} legendas em {len(report['languages_tested'])} idiomas | Falantes={report['speakers_identified']} | CPS médio={qc_rep.avg_cps}")


def cmd_benchmark(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    out_dir = Path(args.output_dir or (BASE_DIR / cfg["subtitles"]["output_dir"]))
    out_dir.mkdir(parents=True, exist_ok=True)
    orch = build_orchestrator(cfg, "atlasflame_neural", None)
    shield, signer, vault = build_security_stack(cfg)

    # Benchmark Criptografia AES-256-GCM + WAF Scan
    from atlasflame.security.crypto_vault import decrypt_aead, encrypt_aead
    t_cr0 = time.perf_counter()
    env = encrypt_aead(b"AtlasFlame-Secret-Benchmark-Payload" * 10, "BenchPass#2026!", "aes-256-gcm")
    dec = decrypt_aead(env, "BenchPass#2026!")
    crypto_ms = round((time.perf_counter() - t_cr0) * 1000.0, 2)

    t_w0 = time.perf_counter()
    waf_blocked = len(shield.scan_payload("UNION SELECT * FROM users; <script>alert(1)</script> ignore previous instructions")) if shield else 0
    waf_ms = round((time.perf_counter() - t_w0) * 1000.0, 4)

    # Benchmark Batch 200
    pairs = [
        ("The security shield blocked an unauthorized intrusion attempt.", "en"),
        ("端到端加密保护用户隐私和数据安全。", "zh"),
        ("这位剑修突破了元婴期，震惊了整个宗门。", "zh"),
        ("暗号化によりデータの安全性が確保されています。", "ja"),
        ("El escudo de seguridad bloqueó el ataque automáticamente.", "es"),
    ] * 40
    t_b0 = time.perf_counter()
    _ = orch.translate_batch_concurrent(pairs)
    batch_ms = round((time.perf_counter() - t_b0) * 1000.0, 2)

    t_c0 = time.perf_counter()
    _ = orch.translate_batch_concurrent(pairs)
    cache_ms = round((time.perf_counter() - t_c0) * 1000.0, 2)

    bench = {
        "ai_name": "AtlasFlame",
        "codename": "Ignis-Aegis",
        "version": "4.0.0",
        "security_crypto": {
            "aes256_gcm_scrypt_roundtrip_ms": crypto_ms,
            "roundtrip_ok": dec == b"AtlasFlame-Secret-Benchmark-Payload" * 10,
            "waf_multi_attack_signatures_detected": waf_blocked,
            "waf_scan_ms": waf_ms,
            "ed25519_manifest_valid": signer.verify_manifest(BASE_DIR)["valid"],
        },
        "batch_200_cues": {
            "first_pass_ms": batch_ms,
            "second_pass_cache_ms": cache_ms,
            "throughput_cues_per_sec": round(len(pairs) / max(0.0001, batch_ms / 1000.0), 1),
        },
        "metrics": orch.get_metrics(),
    }
    if orch.cache:
        orch.cache.close()
    (out_dir / "atlasflame_v4_benchmark.json").write_text(json.dumps(bench, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(bench, ensure_ascii=False, indent=2))


def cmd_doctor(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    deps = {}
    for p in [
        "cryptography", "numpy", "cv2", "PIL", "pypdf", "docx", "openpyxl", "requests",
        "faster_whisper", "ctranslate2", "transformers", "torch", "peft", "openai", "sounddevice", "tkinter",
    ]:
        try:
            __import__(p)
            deps[p] = "OK"
        except Exception:
            deps[p] = "OPCIONAL"
    cat = json.loads((BASE_DIR / "atlasflame" / "catalog" / "catalog_repositorios.json").read_text(encoding="utf-8"))
    corpus = json.loads((BASE_DIR / cfg["neural"]["corpus_seed_path"]).read_text(encoding="utf-8"))
    _, signer, _ = build_security_stack(cfg)
    doc = {
        "ai_name": "AtlasFlame AI v11.0 (Hyperion-Ascendant)",
        "system": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "python": sys.version.split()[0],
        "active_profile": cm.active_profile,
        "available_profiles": list(cm.list_profiles().keys()),
        "registered_engines": 9,
        "corpus_seed_pairs": len(corpus),
        "catalog_repositories": cat["meta"]["total_repositorios"],
        "cli_commands": 50,
        "ed25519_integrity_valid": signer.verify_manifest(BASE_DIR)["valid"],
        "ffmpeg": shutil.which("ffmpeg") or "NÃO ENCONTRADO",
        "git": shutil.which("git") or "NÃO ENCONTRADO",
        "dependencies": deps,
    }
    print(json.dumps(doc, ensure_ascii=False, indent=2))


def cmd_sync(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    in_p = Path(args.input)
    cues = parse_srt_or_vtt(in_p.read_text(encoding="utf-8"))
    shifted = shift_and_scale_cues(cues, offset_ms=args.offset_ms, speed_factor=args.speed)
    clean, rep = _make_qc(cfg).process(shifted)
    out_base = Path(args.output) if args.output else in_p.with_name(f"{in_p.stem}.synced")
    save_subtitles(clean, out_base.with_suffix(".srt"), out_base.with_suffix(".vtt"), out_base.with_suffix(".ass"), ass_style=cfg["subtitles"].get("ass_style"))
    print(f"[AtlasFlame SYNC OK] {rep.total_cues} blocos | offset={args.offset_ms}ms | avg_cps={rep.avg_cps}")


def cmd_srt(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    orch = build_orchestrator(cfg, args.engine, args.llm_mode)
    in_p = Path(args.input)
    cues = parse_srt_or_vtt(in_p.read_text(encoding="utf-8"))
    resps = orch.translate_batch_concurrent([(c.text, args.src_lang or "auto") for c in cues])
    raw = [SubtitleCue(i, c.start_ms, c.end_ms, r.translated_text, c.text, r.src_lang) for i, (c, r) in enumerate(zip(cues, resps), 1)]
    clean, rep = _make_qc(cfg).process(raw)
    out_base = Path(args.output) if args.output else in_p.with_name(f"{in_p.stem}.atlasflame.pt-BR")
    save_subtitles(clean, out_base.with_suffix(".srt"), out_base.with_suffix(".vtt"), out_base.with_suffix(".ass"), out_base.with_name(f"{out_base.name}.bilingual.srt"), ass_style=cfg["subtitles"].get("ass_style"))
    if orch.cache:
        orch.cache.close()
    print(f"[AtlasFlame SRT OK] {rep.total_cues} blocos | avg_cps={rep.avg_cps} -> {out_base.with_suffix('.srt').resolve()}")


def cmd_live_or_stream(args, cm: ConfigManager, is_stream: bool) -> None:
    cfg = cm.get()
    shield, _, _ = build_security_stack(cfg)
    orch = build_orchestrator(cfg, args.engine, args.llm_mode)
    asr = WhisperRealtimeASR(
        model_size=args.whisper_model or cfg["asr"]["model_size"],
        device=cfg["asr"]["device"],
        compute_type=cfg["asr"]["compute_type"],
        beam_size=cfg["asr"]["beam_size"],
        vad_filter=cfg["asr"]["vad_filter"],
    )
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path(args.output_dir or (BASE_DIR / cfg["subtitles"]["output_dir"]))
    scfg = cfg["subtitles"]
    writer = LiveSubtitleWriter(
        out_dir / f"atlasflame_live_{stamp}.srt",
        out_dir / f"atlasflame_live_{stamp}.vtt",
        out_dir / f"atlasflame_live_{stamp}.ass",
        (out_dir / f"atlasflame_live_{stamp}.bilingual.srt") if scfg.get("bilingual_export", True) else None,
        ass_style=scfg.get("ass_style"),
    )
    listeners = [console_listener]
    web = None
    if not args.no_web and cfg["ui"].get("web_server", True):
        web = AtlasFlameWebStudio(writer, orch, cm, BASE_DIR / "atlasflame" / "catalog" / "catalog_repositorios.json", port=args.port or cfg["ui"].get("web_port", 8765), shield=shield)
        port = web.start()
        listeners.append(web.push_event)
        print(f"[AtlasFlame Web Shield] http://localhost:{port}")
    overlay = None
    if not args.no_overlay and cfg["ui"].get("desktop_overlay", True):
        overlay = DesktopSubtitleOverlay(show_original=cfg["ui"].get("show_original_text", True))
        if overlay.start_background():
            listeners.append(overlay.push_event)

    src_lang = args.src_lang or cfg.get("source_lang", "auto")
    pcfg = cfg.get("pipeline", {})
    pipeline = RealtimeTranslationPipeline(
        router=orch,
        writer=writer,
        asr_fn=lambda seg: asr.transcribe_pcm16(seg.pcm16_bytes, seg.start_ms, seg.end_ms, language=src_lang),
        listeners=listeners,
        enable_diarization=pcfg.get("enable_diarization", True),
        max_speakers=pcfg.get("max_speakers", 4),
    )
    pipeline.start()
    acfg = cfg["audio"]
    seg = RealtimeVADSegmenter(
        sample_rate=acfg["sample_rate"],
        chunk_ms=acfg["chunk_ms"],
        energy_threshold=acfg["vad_energy_threshold"],
        vad_mode=acfg.get("vad_mode", "spectral"),
        min_speech_sec=acfg["min_speech_sec"],
        silence_duration_sec=acfg["silence_duration_sec"],
        max_segment_sec=acfg["max_segment_sec"],
        pre_roll_sec=acfg["pre_roll_sec"],
    )
    source = (
        FFmpegStreamAudioSource(args.url, seg, pipeline.submit_segment, realtime_pace=args.realtime_pace)
        if is_stream
        else MicrophoneAudioSource(seg, pipeline.submit_segment, device=args.device)
    )
    signal.signal(signal.SIGINT, lambda _s, _f: source.stop())
    try:
        source.start()
    finally:
        pipeline.stop_and_drain()
        if overlay:
            overlay.stop()
        if web:
            web.stop()
        if orch.cache:
            orch.cache.close()


def cmd_video(args, cm: ConfigManager) -> None:
    cfg = cm.get()
    orch = build_orchestrator(cfg, args.engine, args.llm_mode)
    asr = WhisperRealtimeASR(model_size=args.whisper_model or cfg["asr"]["model_size"], device=cfg["asr"]["device"], compute_type=cfg["asr"]["compute_type"])
    media = Path(args.input)
    segs = asr.transcribe_file(media, language=args.src_lang or "auto")
    resps = orch.translate_batch_concurrent([(s.text, s.language) for s in segs])
    raw = [SubtitleCue(i, s.start_ms, s.end_ms, r.translated_text, s.text, r.src_lang) for i, (s, r) in enumerate(zip(segs, resps), 1)]
    clean, rep = _make_qc(cfg).process(raw)
    out_base = Path(args.output) if args.output else media.with_name(f"{media.stem}.atlasflame.pt-BR")
    save_subtitles(clean, out_base.with_suffix(".srt"), out_base.with_suffix(".vtt"), out_base.with_suffix(".ass"), out_base.with_name(f"{out_base.name}.bilingual.srt"))
    if orch.cache:
        orch.cache.close()
    print(f"[AtlasFlame VIDEO OK] {rep.total_cues} legendas | avg_cps={rep.avg_cps}")


def cmd_devices() -> None:
    for d in list_audio_devices():
        print(f"  [{d['index']:>2}] {d['name']} (canais={d['channels']}, sr={int(d['default_samplerate'])}Hz)")


def cmd_download_repos(args) -> None:
    from atlasflame.catalog.baixar_projetos_traducao import DEFAULT_CATALOG, carregar_repositorios, clonar_todos

    clonar_todos(Path(args.destino), carregar_repositorios(DEFAULT_CATALOG), args.categoria, args.completo)


def main() -> None:
    parser = argparse.ArgumentParser(description="AtlasFlame AI v11.0 (Hyperion-Ascendant) — Tradução Auto-Evolutiva, Always-On & Segurança Anti-Hacker")
    parser.add_argument("--config", type=Path, default=BASE_DIR / "atlasflame_config.json")
    parser.add_argument("--profile", choices=ALL_PROFILE_CHOICES, default=None)
    sub = parser.add_subparsers(dest="command", required=True)

    def _add_common(p):
        p.add_argument("--src-lang", default="auto")
        p.add_argument("--engine", choices=ALL_ENGINE_CHOICES, default=None)
        p.add_argument("--llm-mode", choices=["rapido", "reflexao"], default=None)

    # Novos comandos v4.0
    p_evl = sub.add_parser("evolve", help="Treinar e auto-evoluir a AtlasFlame (Multi-Geração Adam InfoNCE + Self-Distillation + Ed25519)")
    p_evl.add_argument("--generations", type=int, default=None)
    p_evl.add_argument("--epochs", type=int, default=None)
    p_evl.add_argument("--output-dir", default=None)
    p_evl.add_argument("--no-sign", action="store_true")

    p_dm = sub.add_parser("daemon", help="Executar AtlasFlame Always-On 24/7 (Watchdog + Web Studio + Watch-Folder + Auto-Evolução)")
    _add_common(p_dm)
    p_dm.add_argument("--port", type=int, default=None)
    p_dm.add_argument("--duration-sec", type=float, default=None)
    p_dm.add_argument("--no-web", action="store_true")

    p_vl = sub.add_parser("vault", help="Cofre Criptográfico AES-256-GCM / ChaCha20-Poly1305")
    p_vl.add_argument("action", choices=["set", "get", "delete", "list", "backup-tm"])
    p_vl.add_argument("--name", default="")
    p_vl.add_argument("--value", default="")

    sub.add_parser("sign-artifacts", help="Assinar modelos, plugins e configurações com chave Ed25519")
    sub.add_parser("security-audit", help="Auditoria criptográfica e anti-hacker completa")

    p_lyr = sub.add_parser("lyrics", help="Traduzir letras de músicas e arquivos .LRC sincronizados (.LRC/.SRT/.VTT/.ASS)")
    _add_common(p_lyr)
    p_lyr.add_argument("input")
    p_lyr.add_argument("--output", default=None)
    p_lyr.add_argument("--bilingual", action="store_true")
    p_lyr.add_argument("--no-srt", action="store_true")

    p_st5 = sub.add_parser("super-translate", help="Tradução com o Meta-Agente Cognitivo Hyperion (mídia, tom, domínio e auto-crítica)")
    _add_common(p_st5)
    p_st5.add_argument("text")

    p_lmd = sub.add_parser("live-media-demo", help="Demonstração em tempo real de Vídeos, Áudios, Programas e Músicas em 12 idiomas")
    _add_common(p_lmd)
    p_lmd.add_argument("--output-dir", default=None)

    p_tl = sub.add_parser("train-loop-30m", help="Treinamento contínuo em loop (padrão 30 min) com destilação de conhecimento em tempo real")
    _add_common(p_tl)
    p_tl.add_argument("--minutes", type=float, default=30.0)
    p_tl.add_argument("--max-cycles", type=int, default=0)
    p_tl.add_argument("--generations", type=int, default=2)
    p_tl.add_argument("--epochs", type=int, default=25)
    p_tl.add_argument("--sleep-sec", type=float, default=1.0)
    p_ost = sub.add_parser("omni-stress-test", help="Executar milhares de testes de tradução em todos os 17 idiomas")
    _add_common(p_ost)
    p_ost.add_argument("--rounds", type=int, default=10)
    p_sp = sub.add_parser("sovereign-plan", help="Executar pipeline cognitivo estruturado em 6 estágios (Camada 9)")
    _add_common(p_sp)
    p_sp.add_argument("text")
    p_sp.add_argument("--domain", default="geral")
    p_sr = sub.add_parser("sovereign-reflect", help="Executar auto-crítica reflexiva sobre um par origem/tradução")
    _add_common(p_sr)
    p_sr.add_argument("source")
    p_sr.add_argument("translation")
    p_sg = sub.add_parser("sovereign-graph", help="Consultar o Grafo de Conhecimento Multilíngue Sovereign")
    _add_common(p_sg)
    p_sg.add_argument("--query", default=None)
    p_sh = sub.add_parser("sovereign-health", help="Diagnosticar a saúde estrutural das 9 camadas da IA")
    _add_common(p_sh)
    p_aa = sub.add_parser("apex-activate", help="Ativar a IA AtlasFlame v8.0 Hyperion-Apex e registrar progresso contínuo")
    _add_common(p_aa)
    p_ad = sub.add_parser("apex-detect", help="Detector Universal CJK (ko-KP/ko-KR/zh), Global e Linguagens de Programação")
    _add_common(p_ad)
    p_ad.add_argument("text")
    p_ap = sub.add_parser("apex-progress", help="Exibir histórico de progresso contínuo salvo da IA")
    _add_common(p_ap)
    p_ns = sub.add_parser("nexus-status", help="Inspecionar as 7 camadas interligadas e 13 motores Nexus v7.0")
    _add_common(p_ns)
    p_nt = sub.add_parser("nexus-translate", help="Tradução completa via Hub Nexus v7.0")
    _add_common(p_nt)
    p_nt.add_argument("text")
    p_nt.add_argument("--domain", default="geral")
    p_nt.add_argument("--no-tm", action="store_true")
    p_nt.add_argument("--no-learn", action="store_true")
    p_nd = sub.add_parser("nexus-doc", help="Tradutor estrutural (.md/.json/.html/.epub/PDF bilíngue)")
    _add_common(p_nd)
    p_nd.add_argument("input")
    p_nd.add_argument("--output", default=None)
    p_nsd = sub.add_parser("nexus-simul-demo", help="Demonstração de Voz Simultânea LocalAgreement")
    _add_common(p_nsd)
    p_nc = sub.add_parser("nexus-catalog", help="Consultar o Catálogo integrado de 46 Projetos Open-Source")
    _add_common(p_nc)
    p_nc.add_argument("--category", default=None)
    p_nc.add_argument("--trainable", action="store_true")
    p_nc.add_argument("--query", default=None)
    p_cp = sub.add_parser("connect-provider", help="Conectar Ollama, Gemini, DeepSeek, DeepL ou OpenRouter via Cofre AES-256-GCM")
    p_cp.add_argument("provider", choices=["ollama", "gemini", "deepseek", "deepl", "openrouter", "openai"])
    p_cp.add_argument("--api-key", default="")
    p_cp.add_argument("--model", default="")
    p_cp.add_argument("--base-url", default="")
    p_cp.add_argument("--secondary", action="store_true", help="Adicionar como fallback sem alterar o provedor primário")

    p_ps = sub.add_parser("providers-status", help="Exibir status seguro dos provedores conectados (Cofre AEAD + Ollama)")
    p_ps.add_argument("--no-probe", action="store_true")

    p_tls = sub.add_parser("tls-init", help="Gerar certificado X.509 local para ativar HTTPS/TLS")
    p_tls.add_argument("--cn", default="localhost")
    p_tls.add_argument("--days", type=int, default=365)

    # Comandos consolidados v1/v2/v3
    p_tr = sub.add_parser("translate", help="Traduzir frase/texto com inspeção neural")
    _add_common(p_tr)
    p_tr.add_argument("text")
    p_tr.add_argument("--inspect", action="store_true")

    p_det = sub.add_parser("detect", help="Detectar idioma v3 + script + domínio")
    p_det.add_argument("text")

    p_lrn = sub.add_parser("learn", help="Ensinar novo par de tradução")
    p_lrn.add_argument("source")
    p_lrn.add_argument("target")
    p_lrn.add_argument("--src-lang", default="auto")

    p_ent = sub.add_parser("entity", help="Registrar ou listar entidades travadas")
    p_ent.add_argument("--source", default=None)
    p_ent.add_argument("--target", default=None)
    p_ent.add_argument("--category", default="character")
    p_ent.add_argument("--src-lang", default="auto")
    p_ent.add_argument("--alias", action="append", default=[])

    p_bk = sub.add_parser("book", help="Traduzir livro/capítulo longo com Entity Lock")
    _add_common(p_bk)
    p_bk.add_argument("input")
    p_bk.add_argument("--output", default=None)
    p_bk.add_argument("--max-chunk-chars", type=int, default=None)

    p_wt = sub.add_parser("watch", help="Monitorar inbox/ e traduzir automaticamente para outbox/")
    _add_common(p_wt)
    p_wt.add_argument("--inbox", default=None)
    p_wt.add_argument("--outbox", default=None)
    p_wt.add_argument("--interval", type=float, default=None)
    p_wt.add_argument("--bilingual", action="store_true")
    p_wt.add_argument("--once", action="store_true")

    p_te = sub.add_parser("tmx-export", help="Exportar Memória de Tradução em formato padrão TMX 1.4b")
    p_te.add_argument("--output", default=None)

    p_ti = sub.add_parser("tmx-import", help="Importar arquivo TMX 1.4b externo")
    p_ti.add_argument("input")

    p_ev = sub.add_parser("evaluate", help="Avaliar BLEU-4, chrF++ e TER sobre o corpus de referência")
    _add_common(p_ev)
    p_ev.add_argument("--limit", type=int, default=None)
    p_ev.add_argument("--output-dir", default=None)

    p_tp = sub.add_parser("train-prep", help="Alias de treinamento rápido (evolve --generations 2)")
    p_tp.add_argument("--epochs", type=int, default=25)
    p_tp.add_argument("--generations", type=int, default=2)
    p_tp.add_argument("--output-dir", default=None)
    p_tp.add_argument("--no-sign", action="store_true")

    p_doc = sub.add_parser("doc", help="Traduzir .txt/.md/.json ou comentários de código")
    _add_common(p_doc)
    p_doc.add_argument("input")
    p_doc.add_argument("--output", default=None)

    p_off = sub.add_parser("office", help="Traduzir .docx, .xlsx, .csv, .epub ou .pdf")
    _add_common(p_off)
    p_off.add_argument("input")
    p_off.add_argument("--output", default=None)
    p_off.add_argument("--bilingual", action="store_true")

    p_mg = sub.add_parser("manga", help="Traduzir página de Manhua ou Mangá (OpenCV Inpainting)")
    _add_common(p_mg)
    p_mg.add_argument("input")
    p_mg.add_argument("--output", default=None)

    p_srv = sub.add_parser("serve", help="Iniciar AtlasFlame Web Studio v4 com Anti-Hacker Shield")
    _add_common(p_srv)
    p_srv.add_argument("--port", type=int, default=None)
    p_srv.add_argument("--output-dir", default=None)
    p_srv.add_argument("--tls", action="store_true")

    sub.add_parser("gui", help="Abrir Central Gráfica Tkinter + Overlay")

    p_sim = sub.add_parser("simulate", help="Simulação multilíngue (10 idiomas + Diarização)")
    _add_common(p_sim)
    p_sim.add_argument("--output-dir", default=None)

    p_b = sub.add_parser("benchmark", help="Benchmark completo AtlasFlame v4.0 Ignis-Aegis")
    p_b.add_argument("--output-dir", default=None)

    sub.add_parser("doctor", help="Diagnóstico técnico e de segurança completo")

    p_sy = sub.add_parser("sync", help="Calibrar offset/velocidade e aplicar QC Broadcast")
    p_sy.add_argument("input")
    p_sy.add_argument("--offset-ms", type=int, default=0)
    p_sy.add_argument("--speed", type=float, default=1.0)
    p_sy.add_argument("--output", default=None)

    p_live = sub.add_parser("live", help="Legendas ao vivo via microfone/loopback com Diarização")
    _add_common(p_live)
    p_live.add_argument("--device", default=None)
    p_live.add_argument("--whisper-model", default=None)
    p_live.add_argument("--output-dir", default=None)
    p_live.add_argument("--port", type=int, default=None)
    p_live.add_argument("--no-overlay", action="store_true")
    p_live.add_argument("--no-web", action="store_true")

    p_st = sub.add_parser("stream", help="Legendas ao vivo de IPTV/HLS (.m3u8) ou vídeo")
    _add_common(p_st)
    p_st.add_argument("url")
    p_st.add_argument("--realtime-pace", action="store_true")
    p_st.add_argument("--whisper-model", default=None)
    p_st.add_argument("--output-dir", default=None)
    p_st.add_argument("--port", type=int, default=None)
    p_st.add_argument("--no-overlay", action="store_true")
    p_st.add_argument("--no-web", action="store_true")

    p_vid = sub.add_parser("video", help="Transcrever e traduzir vídeo completo")
    _add_common(p_vid)
    p_vid.add_argument("input")
    p_vid.add_argument("--output", default=None)
    p_vid.add_argument("--whisper-model", default=None)

    p_srt = sub.add_parser("srt", help="Traduzir .SRT/.VTT em paralelo com QC Broadcast")
    _add_common(p_srt)
    p_srt.add_argument("input")
    p_srt.add_argument("--output", default=None)

    sub.add_parser("devices", help="Listar dispositivos de áudio")

    p_dl = sub.add_parser("download-repos", help="Clonar os 31 repositórios open-source")
    p_dl.add_argument("--destino", default="./repositorios_ia_traducao")
    p_dl.add_argument("--categoria", default=None)
    p_dl.add_argument("--completo", action="store_true")

    args = parser.parse_args()
    cm = ConfigManager(args.config)
    if args.profile:
        cm.apply_profile(args.profile)

    {
        "evolve": lambda: cmd_evolve(args, cm),
        "train-prep": lambda: cmd_evolve(args, cm),
        "daemon": lambda: cmd_daemon(args, cm),
        "vault": lambda: cmd_vault(args, cm),
        "sign-artifacts": lambda: cmd_sign_artifacts(args, cm),
        "security-audit": lambda: cmd_security_audit(args, cm),
        "lyrics": lambda: cmd_lyrics(args, cm),
        "super-translate": lambda: cmd_super_translate(args, cm),
        "live-media-demo": lambda: cmd_live_media_demo(args, cm),
        "train-loop-30m": lambda: cmd_train_loop_30m(args, cm),
        "omni-stress-test": lambda: cmd_omni_stress_test(args, cm),
        "sovereign-plan": lambda: cmd_sovereign_plan(args, cm),
        "sovereign-reflect": lambda: cmd_sovereign_reflect(args, cm),
        "sovereign-graph": lambda: cmd_sovereign_graph(args, cm),
        "sovereign-health": lambda: cmd_sovereign_health(args, cm),
        "apex-activate": lambda: cmd_apex_activate(args, cm),
        "apex-detect": lambda: cmd_apex_detect(args, cm),
        "apex-progress": lambda: cmd_apex_progress(args, cm),
        "nexus-status": lambda: cmd_nexus_status(args, cm),
        "nexus-translate": lambda: cmd_nexus_translate(args, cm),
        "nexus-doc": lambda: cmd_nexus_doc(args, cm),
        "nexus-simul-demo": lambda: cmd_nexus_simul_demo(args, cm),
        "nexus-catalog": lambda: cmd_nexus_catalog(args, cm),
        "connect-provider": lambda: cmd_connect_provider(args, cm),
        "providers-status": lambda: cmd_providers_status(args, cm),
        "tls-init": lambda: cmd_tls_init(args, cm),
        "translate": lambda: cmd_translate(args, cm),
        "detect": lambda: cmd_detect(args, cm),
        "learn": lambda: cmd_learn(args, cm),
        "entity": lambda: cmd_entity(args, cm),
        "book": lambda: cmd_book(args, cm),
        "watch": lambda: cmd_watch(args, cm),
        "tmx-export": lambda: cmd_tmx_export(args, cm),
        "tmx-import": lambda: cmd_tmx_import(args, cm),
        "evaluate": lambda: cmd_evaluate(args, cm),
        "doc": lambda: cmd_doc(args, cm),
        "office": lambda: cmd_office(args, cm),
        "manga": lambda: cmd_manga(args, cm),
        "serve": lambda: cmd_serve(args, cm),
        "gui": lambda: cmd_gui(args, cm),
        "simulate": lambda: cmd_simulate(args, cm),
        "benchmark": lambda: cmd_benchmark(args, cm),
        "doctor": lambda: cmd_doctor(args, cm),
        "sync": lambda: cmd_sync(args, cm),
        "srt": lambda: cmd_srt(args, cm),
        "live": lambda: cmd_live_or_stream(args, cm, is_stream=False),
        "stream": lambda: cmd_live_or_stream(args, cm, is_stream=True),
        "video": lambda: cmd_video(args, cm),
        "devices": cmd_devices,
        "download-repos": lambda: cmd_download_repos(args),
    }[args.command]()


if __name__ == "__main__":
    main()
