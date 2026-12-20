"""AtlasFlame Nexus System Hub (v7.0 Hyperion-Nexus) — 7 Camadas Interligadas."""
from __future__ import annotations
import json
import time
from pathlib import Path
from atlasflame.core.simul_agreement_bridge import AtlasFlameSimulAgreementStream
from atlasflame.core.super_cognitive_agent import HyperionSuperCognitiveAgent
from atlasflame.engines.orchestrator import AtlasFlameOrchestrator
from atlasflame.media.lyrics_music_translator import AtlasFlameLyricsTranslator
from atlasflame.media.nexus_doc_bridge import NexusDocumentBridge
from atlasflame.neural.nexus_adaptive_bridge import NexusAdaptiveMemoryBridge

SUITE_ROOT = Path(__file__).resolve().parent.parent / "integrations" / "open_source_suite"
CATALOG_46_PATH = Path(__file__).resolve().parent.parent / "catalog" / "open_source_46_catalog.json"

class AtlasFlameNexusHub:
    def __init__(self, orchestrator: AtlasFlameOrchestrator, adaptive_tm_path: str | Path = "output/atlasflame_v7_adaptive_tm.sqlite3") -> None:
        self.orchestrator = orchestrator
        self.cognitive_agent = HyperionSuperCognitiveAgent(orchestrator, context_window=16)
        self.adaptive_tm = NexusAdaptiveMemoryBridge(adaptive_tm_path)
        self.lyrics_translator = AtlasFlameLyricsTranslator(orchestrator)
        self.doc_bridge = NexusDocumentBridge(orchestrator)
        self.simul_stream = AtlasFlameSimulAgreementStream(orchestrator)

    def smart_translate(self, text: str, src_lang: str = "auto", tgt_lang: str = "pt", domain: str = "geral", use_adaptive_tm: bool = True, auto_learn: bool = True) -> dict:
        t0 = time.perf_counter()
        tm_hit = None
        if use_adaptive_tm:
            lookup_lang = src_lang if src_lang != "auto" else "en"
            tm_hit = self.adaptive_tm.lookup(text, src_lang=lookup_lang, tgt_lang=tgt_lang, domain=domain)
            if tm_hit["hit_type"] == "exact":
                return {"ai_version": "AtlasFlame AI v11.0 (Hyperion-Ascendant)", "source_text": text, "translated_text": tm_hit["translation"], "source_layer": "layer_2_adaptive_tm_exact", "tm_score": 1.0, "latency_ms": round((time.perf_counter() - t0) * 1000.0, 3)}
        cog = self.cognitive_agent.process(text, src_lang=src_lang, tgt_lang=tgt_lang)
        if auto_learn and cog.translated_text:
            self.adaptive_tm.learn(text, cog.translated_text, src_lang=cog.detected_lang, tgt_lang=tgt_lang, domain=cog.domain)
        return {
            "ai_version": "AtlasFlame AI v11.0 (Hyperion-Ascendant)",
            "source_text": text,
            "translated_text": cog.translated_text,
            "source_layer": "layer_1_3_cognitive_orchestrator",
            "detected_lang": cog.detected_lang,
            "lang_confidence": cog.lang_confidence,
            "media_type": cog.media_type,
            "domain": cog.domain,
            "emotional_tone": cog.emotional_tone,
            "engine_used": cog.engine_used,
            "quality_score": cog.quality_score,
            "recommended_duration_ms": cog.recommended_duration_ms,
            "estimated_cps": cog.estimated_cps,
            "context_window_depth": cog.context_window_depth,
            "adaptive_tm_fuzzy_candidates": tm_hit["fuzzy_candidates"] if tm_hit else [],
            "cognitive_notes": cog.cognitive_notes,
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 3),
        }

    def query_open_source_catalog(self, category: str | None = None, trainable_only: bool = False, query: str | None = None) -> dict:
        data = json.loads(CATALOG_46_PATH.read_text(encoding="utf-8"))
        projects = data["projects"]
        if category:
            projects = [p for p in projects if p["category"].lower() == category.lower()]
        if trainable_only:
            projects = [p for p in projects if p.get("supports_training")]
        if query:
            q = query.lower()
            projects = [p for p in projects if q in p["name"].lower() or q in p["summary"].lower() or any(q in s.lower() for s in p.get("stack", []))]
        return {"catalog_version": data["version"], "total_in_catalog": len(data["projects"]), "matched": len(projects), "categories": data["categories"], "projects": projects}

    def inspect_topology(self) -> dict:
        cat = json.loads(CATALOG_46_PATH.read_text(encoding="utf-8"))
        return {
            "system": "AtlasFlame AI v11.0 (Hyperion-Ascendant)",
            "total_layers": 9,
            "layers": {
                "layer_1_cognitive_perception": {"modules": ["lang_detector_v3 (14 idiomas)", "domain_router", "HyperionSuperCognitiveAgent"], "episodic_memory_capacity": self.cognitive_agent.episodic_memory.maxlen},
                "layer_2_dual_memory": {"modules": ["SemanticMemory RRF", "AdaptiveTranslationMemory (SQLite WAL)", "Glossary", "EntityTracker"], "adaptive_tm_db": str(self.adaptive_tm.db_path)},
                "layer_3_multi_engine_execution": {"registered_engines_now": list(self.orchestrator.engines.keys()), "supported_nextgen_engines": ["translategemma", "seedx_7b", "madlad_m2m", "agentic_mqm_3pass"], "total_engine_ecosystem": 13},
                "layer_4_realtime_voice_and_media": {"modules": ["SimulStreaming LocalAgreementBuffer", "Whisper ASR + AudioCapture", "LyricsMusicTranslator (.LRC/.SRT/.VTT/.ASS)", "SpeakerDiarizer"]},
                "layer_5_documents_and_browser": {"modules": ["NexusDocumentBridge (.md/.json/.html/.epub/PDF bilíngue)", "Browser Extension Manifest V3", "Browser Web ONNX App"], "mv3_extension_present": (SUITE_ROOT / "19_browser_extension_mv3" / "manifest.json").exists(), "web_onnx_present": (SUITE_ROOT / "08_browser_web_translator" / "index.html").exists()},
                "layer_6_training_and_open_source_catalog": {"modules": ["AtlasFlameSelfEvolutionTrainer", "prepare_parallel_corpus", "train_seq2seq_mt", "train_llm_translation_lora", "train_spm_and_export", "OpenNMT/Marian/OpusFilter/LLaMA-Factory YAML"], "open_source_projects_cataloged": len(cat["projects"]), "dashboard_html_present": (SUITE_ROOT / "catalog" / "dashboard.html").exists()},
                "layer_7_zero_trust_security": {"modules": ["AES-256-GCM SecretVault", "Ed25519 Artifact Signer", "Anti-Hacker WAF & Rate Limiter", "AST Plugin Sandbox", "Hash-Chained Audit Log"]},
                "layer_8_apex_cjk_nvidia_and_continuous_progress": {"modules": ["DetectorUniversal (ko-KP/ko-KR/zh-Hans/zh-Hant/fa/he + 6 Code Langs)", "NVIDIA NIM/NeMo + Gemini v6 Core", "ContinuousProgressTracker", "SavedTestsReport"]},
                "layer_9_sovereign_cognitive_structure": {"modules": ["SovereignKnowledgeGraph", "SelfReflectionRefiner", "SovereignTaskPlanner (6 Stages)", "SystemHealthMonitor"]},
            },
        }

    def close(self) -> None:
        self.adaptive_tm.close()
        if self.orchestrator.cache:
            self.orchestrator.cache.close()
