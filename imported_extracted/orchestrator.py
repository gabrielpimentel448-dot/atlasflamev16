"""
AtlasFlame Ignis-Nova Orchestrator v3.0:
- Orquestra os 9 motores de IA + Plugins dinâmicos + MBR Consensus Decoding (chrF++ + Guardrail + Cross-Attention)
- Integra EntityConsistencyTracker (trava de nomes de personagens, seitas, títulos e termos entre capítulos/episódios)
- Integra AuditTelemetryLogger (logs JSONL + medidor de tokens e economia vs APIs pagas)
- Inclui translate_long_document() para capítulos longos, livros e webnovels com contexto contínuo.
"""

from __future__ import annotations

import collections
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from atlasflame.core.audit_logger import AuditTelemetryLogger
from atlasflame.core.chunker import reassemble_chunks, split_long_document
from atlasflame.core.domain_router import classify_domain
from atlasflame.core.entity_tracker import EntityConsistencyTracker
from atlasflame.core.glossary import (
    GlossaryManager,
    has_unrestored_placeholders,
    restore_tags,
    strip_and_store_tags,
)
from atlasflame.core.lang_detector_v3 import detect_language_v3
from atlasflame.core.languages import is_chinese, normalize_lang_code
from atlasflame.engines.atlasflame_neural_engine import AtlasFlameNeuralEngine
from atlasflame.engines.base import (
    EngineCircuitBreaker,
    RollingContextWindow,
    TranslationCache,
    TranslationEngine,
    TranslationRequest,
    TranslationResponse,
)
from atlasflame.neural.mbr_reranker import MBRCandidate, MBRConsensusReranker
from atlasflame.plugins.plugin_loader import PluginRegistry

CJK_CHAR_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]")


class QualityGuardrail:
    def __init__(
        self,
        enabled: bool = True,
        detect_cjk_leak: bool = True,
        detect_broken_tags: bool = True,
        min_length_ratio: float = 0.25,
        max_length_ratio: float = 4.2,
        auto_fallback_on_low_quality: bool = True,
    ) -> None:
        self.enabled = enabled
        self.detect_cjk_leak = detect_cjk_leak
        self.detect_broken_tags = detect_broken_tags
        self.min_length_ratio = min_length_ratio
        self.max_length_ratio = max_length_ratio
        self.auto_fallback_on_low_quality = auto_fallback_on_low_quality

    def evaluate(
        self,
        original: str,
        translated: str,
        src_lang: str,
        tgt_lang: str,
        glossary: dict[str, str] | None = None,
    ) -> tuple[float, list[str]]:
        if not self.enabled:
            return 1.0, []

        flags: list[str] = []
        score = 1.0
        t_clean = translated.strip()
        o_clean = original.strip()

        if not t_clean:
            return 0.0, ["empty_output"]

        if self.detect_cjk_leak and tgt_lang == "pt":
            cjk_hits = len(CJK_CHAR_RE.findall(t_clean))
            if cjk_hits >= 2:
                flags.append(f"cjk_leak:{cjk_hits}")
                score -= 0.45

        if self.detect_broken_tags and has_unrestored_placeholders(t_clean):
            flags.append("broken_tag_placeholder")
            score -= 0.35

        if t_clean.startswith("[AtlasFlame/"):
            flags.append("fallback_passthrough")
            score -= 0.25

        if glossary:
            missing = sum(1 for v in glossary.values() if v.lower() not in t_clean.lower())
            if missing > 0:
                flags.append(f"glossary_miss:{missing}")
                score -= min(0.25, 0.12 * missing)

        if not is_chinese(src_lang) and src_lang not in {"ja", "ko"} and len(o_clean) >= 12:
            ratio = len(t_clean) / max(1, len(o_clean))
            if ratio < self.min_length_ratio or ratio > self.max_length_ratio:
                flags.append(f"abnormal_length_ratio:{ratio:.2f}")
                score -= 0.30

        return max(0.0, round(score, 3)), flags


class AtlasFlameOrchestrator:
    def __init__(
        self,
        engines: dict[str, TranslationEngine],
        strategy: str = "auto",
        fallback_order: list[str] | None = None,
        glossary: GlossaryManager | None = None,
        entity_tracker: EntityConsistencyTracker | None = None,
        audit_logger: AuditTelemetryLogger | None = None,
        cache: TranslationCache | None = None,
        context_window: RollingContextWindow | None = None,
        target_lang: str = "pt",
        quality_guard: QualityGuardrail | None = None,
        plugins: PluginRegistry | None = None,
        domain_routing: bool = True,
        cb_failure_threshold: int = 3,
        cb_recovery_timeout_sec: float = 45.0,
        max_workers: int = 4,
    ) -> None:
        self.plugins = plugins or PluginRegistry()
        self.engines = dict(engines)
        self.engines.update(self.plugins.engines)
        self.strategy = strategy
        self.fallback_order = fallback_order or list(self.engines.keys())
        self.glossary = glossary or GlossaryManager()
        self.entity_tracker = entity_tracker or EntityConsistencyTracker()
        self.audit_logger = audit_logger or AuditTelemetryLogger()
        self.cache = cache
        self.context_window = context_window or RollingContextWindow(6)
        self.target_lang = normalize_lang_code(target_lang)
        self.quality_guard = quality_guard or QualityGuardrail()
        self.domain_routing = domain_routing
        self.max_workers = max(1, max_workers)
        self.mbr_reranker = MBRConsensusReranker()

        self.breakers: dict[str, EngineCircuitBreaker] = {
            name: EngineCircuitBreaker(cb_failure_threshold, cb_recovery_timeout_sec)
            for name in self.engines
        }

        self._stats_lock = threading.Lock()
        self._latencies: collections.deque[float] = collections.deque(maxlen=500)
        self.stats = {
            "total_requests": 0,
            "cache_hits": 0,
            "consensus_runs": 0,
            "quality_fallbacks": 0,
            "circuit_skips": 0,
            "learned_pairs": 0,
            "entity_drifts_flagged": 0,
            "by_engine": {},
            "by_lang": {},
            "by_domain": {},
            "avg_latency_ms": 0.0,
            "p50_latency_ms": 0.0,
            "p95_latency_ms": 0.0,
            "max_latency_ms": 0.0,
        }

    @property
    def neural_engine(self) -> AtlasFlameNeuralEngine | None:
        eng = self.engines.get("atlasflame_neural")
        return eng if isinstance(eng, AtlasFlameNeuralEngine) else None

    def learn(self, src_text: str, tgt_text: str, src_lang: str = "auto") -> dict:
        source = normalize_lang_code(src_lang)
        if source == "auto":
            source = detect_language_v3(src_text).lang
        res = {"src_lang": source, "src": src_text.strip(), "tgt": tgt_text.strip()}
        if self.neural_engine:
            res.update(self.neural_engine.learn(src_text, tgt_text, src_lang=source))
        if self.cache:
            for eng_name in self.engines:
                k = self.cache.make_key(eng_name, source, self.target_lang, src_text.strip(), None)
                self.cache.put(k, eng_name, source, self.target_lang, src_text.strip(), tgt_text.strip())
        with self._stats_lock:
            self.stats["learned_pairs"] += 1
        return res

    def _apply_post_hooks(self, original: str, translated: str, src_lang: str) -> tuple[str, list[str]]:
        out = self.glossary.enforce_post_translation(original, translated, src_lang)
        out, drifts = self.entity_tracker.enforce(original, out)
        if drifts:
            with self._stats_lock:
                self.stats["entity_drifts_flagged"] += len(drifts)
        for hook in self.plugins.post_hooks:
            try:
                out = hook(original, out, src_lang)
            except Exception:
                pass
        return out, drifts

    def _pick_order(self, src_lang: str, domain_hints: list[str] | None = None) -> list[str]:
        if self.strategy not in {"auto", "consensus"} and self.strategy in self.engines:
            rest = [e for e in self.fallback_order if e != self.strategy and e in self.engines]
            return [self.strategy] + rest

        preferred: list[str] = []
        if is_chinese(src_lang) and "hunyuan" in self.engines:
            preferred.append("hunyuan")
        if self.domain_routing and domain_hints:
            for hint in domain_hints:
                if hint in self.engines and hint not in preferred:
                    preferred.append(hint)
        for name in self.fallback_order:
            if name in self.engines and name not in preferred:
                preferred.append(name)
        for name in self.engines:
            if name not in preferred:
                preferred.append(name)
        return preferred

    def _record_all(
        self,
        engine_name: str,
        src_lang: str,
        tgt_lang: str,
        domain: str,
        src_text: str,
        tgt_text: str,
        latency_ms: float,
        from_cache: bool,
        quality_score: float,
    ) -> None:
        with self._stats_lock:
            self.stats["total_requests"] += 1
            if from_cache:
                self.stats["cache_hits"] += 1
            self.stats["by_engine"][engine_name] = self.stats["by_engine"].get(engine_name, 0) + 1
            self.stats["by_lang"][src_lang] = self.stats["by_lang"].get(src_lang, 0) + 1
            self.stats["by_domain"][domain] = self.stats["by_domain"].get(domain, 0) + 1
            self._latencies.append(latency_ms)
            ordered = sorted(self._latencies)
            n = len(ordered)
            self.stats["avg_latency_ms"] = round(sum(ordered) / n, 3)
            self.stats["p50_latency_ms"] = round(ordered[int(0.50 * (n - 1))], 3)
            self.stats["p95_latency_ms"] = round(ordered[int(0.95 * (n - 1))], 3)
            self.stats["max_latency_ms"] = round(ordered[-1], 3)

        self.audit_logger.record(
            src_lang=src_lang,
            tgt_lang=tgt_lang,
            engine=engine_name,
            domain=domain,
            src_text=src_text,
            tgt_text=tgt_text,
            latency_ms=latency_ms,
            from_cache=from_cache,
            quality_score=quality_score,
        )

    def get_metrics(self) -> dict:
        with self._stats_lock:
            neural_meta = {}
            if self.neural_engine:
                neural_meta = {
                    "vocab_size": self.neural_engine.tokenizer.vocab_size,
                    "bpe_merges": len(self.neural_engine.tokenizer.merges),
                    "memory_pairs": len(self.neural_engine.memory.entries),
                    "hybrid_rrf_enabled": self.neural_engine.memory._dense_matrix is not None,
                    "checkpoint_loaded": getattr(self.neural_engine, "checkpoint_loaded", False),
                    "residual_proj_trained": getattr(self.neural_engine, "proj_matrix", None) is not None,
                    "idioms_chengyu": len(self.neural_engine.idioms),
                    "transformer_d_model": self.neural_engine.transformer.d_model,
                    "transformer_heads": self.neural_engine.transformer.n_heads,
                }
            return {
                "ai_name": "AtlasFlame",
                "codename": "Hyperion-Ascendant",
                "version": "11.0.0",
                "strategy": self.strategy,
                "registered_engines": list(self.engines.keys()),
                "loaded_plugins": list(self.plugins.loaded_files),
                "blocked_plugins": list(getattr(self.plugins, "blocked_files", [])),
                "neural_core": neural_meta,
                "entities_tracked": len(self.entity_tracker.entities),
                "cost_and_tokens": self.audit_logger.summary(),
                "stats": dict(self.stats),
                "circuit_breakers": {k: cb.snapshot() for k, cb in self.breakers.items()},
            }

    def _run_mbr_consensus(
        self,
        clean_text: str,
        tags: list[tuple[str, str]],
        source: str,
        target: str,
        domain: str,
        matched_glossary: dict[str, str],
        order: list[str],
        t0: float,
    ) -> TranslationResponse:
        mbr_candidates: list[MBRCandidate] = []
        errors: list[str] = []

        for eng_name in order:
            cb = self.breakers[eng_name]
            if not cb.allow_request():
                with self._stats_lock:
                    self.stats["circuit_skips"] += 1
                continue
            req = TranslationRequest(
                text=clean_text,
                src_lang=source,
                tgt_lang=target,
                glossary=matched_glossary or None,
                context=self.context_window.snapshot(),
            )
            try:
                raw_tr = self.engines[eng_name].translate(req)
                tr, drifts = self._apply_post_hooks(clean_text, raw_tr, source)
                final_txt = restore_tags(tr, tags)
                q_score, q_flags = self.quality_guard.evaluate(clean_text, final_txt, source, target, matched_glossary)
                q_flags.extend(drifts)
                align = 0.75
                if self.neural_engine:
                    align = self.neural_engine.neural_inspect(clean_text, final_txt)["alignment_score"]
                cb.record_success()
                mbr_candidates.append(MBRCandidate(eng_name, final_txt, q_score, align, q_flags))
            except Exception as exc:
                cb.record_failure(str(exc))
                errors.append(f"{eng_name}: {exc}")

        if not mbr_candidates:
            raise RuntimeError("AtlasFlame MBR Consensus sem candidatos válidos:\n  - " + "\n  - ".join(errors))

        winner, _ = self.mbr_reranker.select_best(mbr_candidates)
        with self._stats_lock:
            self.stats["consensus_runs"] += 1
        self.context_window.add(clean_text, winner.text)
        lat = (time.perf_counter() - t0) * 1000.0
        eng_id = f"mbr:{winner.engine_name}"
        self._record_all(eng_id, source, target, domain, clean_text, winner.text, lat, False, winner.final_score)
        return TranslationResponse(winner.text, eng_id, source, target, lat, False, winner.final_score, winner.flags)

    def translate(self, text: str, src_lang: str = "auto", tgt_lang: str | None = None) -> TranslationResponse:
        t0 = time.perf_counter()
        target = normalize_lang_code(tgt_lang or self.target_lang)
        source = normalize_lang_code(src_lang)
        if source == "auto":
            source = detect_language_v3(text).lang

        dom_info = classify_domain(text)

        if source == target:
            lat = (time.perf_counter() - t0) * 1000.0
            self._record_all("passthrough", source, target, dom_info.domain, text, text.strip(), lat, True, 1.0)
            return TranslationResponse(text.strip(), "passthrough", source, target, lat, True, 1.0, [])

        clean_text, tags = strip_and_store_tags(text)
        matched_glossary = self.glossary.match_terms(clean_text, source)
        # Injeta entidades travadas do projeto no glossário efetivo
        matched_glossary.update(self.entity_tracker.match_in_text(clean_text))

        order = self._pick_order(source, dom_info.recommended_engines)

        if self.strategy == "consensus":
            return self._run_mbr_consensus(clean_text, tags, source, target, dom_info.domain, matched_glossary, order, t0)

        errors: list[str] = []
        best_low_quality: tuple[float, TranslationResponse] | None = None

        for eng_name in order:
            breaker = self.breakers[eng_name]
            if not breaker.allow_request():
                with self._stats_lock:
                    self.stats["circuit_skips"] += 1
                errors.append(f"{eng_name}: circuit_open")
                continue

            engine = self.engines[eng_name]
            cache_key = (
                self.cache.make_key(eng_name, source, target, clean_text, matched_glossary)
                if self.cache
                else None
            )
            if self.cache and cache_key:
                cached = self.cache.get(cache_key)
                if cached is not None:
                    final_txt = restore_tags(cached, tags)
                    self.context_window.add(text, final_txt)
                    lat = (time.perf_counter() - t0) * 1000.0
                    self._record_all(eng_name, source, target, dom_info.domain, text, final_txt, lat, True, 1.0)
                    return TranslationResponse(final_txt, eng_name, source, target, lat, True, 1.0, [])

            req = TranslationRequest(
                text=clean_text,
                src_lang=source,
                tgt_lang=target,
                glossary=matched_glossary or None,
                context=self.context_window.snapshot(),
            )
            try:
                translated = engine.translate(req)
                translated, drifts = self._apply_post_hooks(clean_text, translated, source)
                final_txt = restore_tags(translated, tags)
                q_score, q_flags = self.quality_guard.evaluate(clean_text, final_txt, source, target, matched_glossary)
                q_flags.extend(drifts)

                if q_score < 0.65 and self.quality_guard.auto_fallback_on_low_quality and eng_name != order[-1]:
                    with self._stats_lock:
                        self.stats["quality_fallbacks"] += 1
                    candidate = TranslationResponse(final_txt, eng_name, source, target, (time.perf_counter() - t0) * 1000.0, False, q_score, q_flags)
                    if best_low_quality is None or q_score > best_low_quality[0]:
                        best_low_quality = (q_score, candidate)
                    continue

                breaker.record_success()
                if self.cache and cache_key:
                    self.cache.put(cache_key, eng_name, source, target, clean_text, translated)
                self.context_window.add(text, final_txt)
                lat = (time.perf_counter() - t0) * 1000.0
                self._record_all(eng_name, source, target, dom_info.domain, text, final_txt, lat, False, q_score)
                return TranslationResponse(final_txt, eng_name, source, target, lat, False, q_score, q_flags)
            except Exception as exc:
                breaker.record_failure(str(exc))
                errors.append(f"{eng_name}: {exc}")

        if best_low_quality is not None:
            resp = best_low_quality[1]
            self._record_all(resp.engine_name, source, target, dom_info.domain, text, resp.translated_text, resp.latency_ms, False, resp.quality_score)
            return resp

        raise RuntimeError("AtlasFlame: todos os motores falharam:\n  - " + "\n  - ".join(errors))

    def translate_long_document(self, content: str, src_lang: str = "auto", max_chunk_chars: int = 900) -> tuple[str, dict]:
        """Traduz livros, capítulos de webnovels ou artigos extensos preservando contexto e entidades."""
        chunks = split_long_document(content, max_chunk_chars=max_chunk_chars)
        translated_pairs = []
        total_flags = 0
        for ch in chunks:
            resp = self.translate(ch.text, src_lang=src_lang)
            translated_pairs.append((ch, resp.translated_text))
            total_flags += len(resp.quality_flags or [])
        reassembled = reassemble_chunks(translated_pairs)
        return reassembled, {
            "total_chunks": len(chunks),
            "entities_locked": len(self.entity_tracker.entities),
            "quality_flags_count": total_flags,
        }

    def translate_batch_concurrent(
        self,
        items: list[tuple[str, str]],
        tgt_lang: str | None = None,
    ) -> list[TranslationResponse]:
        if not items:
            return []

        unique_keys: list[tuple[str, str]] = []
        seen: dict[tuple[str, str], int] = {}
        mapping: list[int] = []
        for text, lang in items:
            key = (text, lang)
            if key not in seen:
                seen[key] = len(unique_keys)
                unique_keys.append(key)
            mapping.append(seen[key])

        workers = min(self.max_workers, max(1, len(unique_keys)))
        if workers == 1:
            unique_results = [self.translate(t, src_lang=l, tgt_lang=tgt_lang) for t, l in unique_keys]
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                unique_results = list(
                    pool.map(lambda pair: self.translate(pair[0], src_lang=pair[1], tgt_lang=tgt_lang), unique_keys)
                )
        return [unique_results[idx] for idx in mapping]
