"""
AtlasFlame Sovereign Cognitive Architecture — Camada 9 (v9.0 Hyperion-Sovereign):
Adiciona estrutura cognitiva de alto nível e aprimora a inteligência do sistema:
  1) SovereignKnowledgeGraph: Grafo Semântico Multilíngue persistente (nós, relações, domínios e equivalentes)
  2) SelfReflectionRefiner: Auto-crítica estruturada pós-tradução (números, placeholders, comprimento, confiança)
  3) SovereignTaskPlanner: Planejador de execução em estágios (Percepção -> Proteção -> Memória -> Execução -> Auto-Crítica -> Grafo)
  4) SystemHealthMonitor: Diagnóstico estrutural completo das 9 camadas, pesos neurais, memória e segurança.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"(\{\{[^}]+\}\}|\{[^}]+\}|%[sdif]|`[^`]+`)")
NUMBER_RE = re.compile(r"\b\d+(?:[.,]\d+)?\b")


class SovereignKnowledgeGraph:
    """Grafo Semântico Multilíngue leve e persistente em JSON para coerência conceitual."""

    def __init__(self, graph_path: Path) -> None:
        self.graph_path = graph_path
        self.graph_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.graph_path.exists():
            self._save({
                "version": "11.0.0",
                "codename": "Hyperion-Ascendant",
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "concepts": {
                    "AtlasFlame": {"domain": "ai_system", "translations": {"pt": "AtlasFlame", "en": "AtlasFlame"}, "relations": ["uses:Hyperion-Sovereign", "has:9_layers"]},
                    "Knowledge Graph": {"domain": "ai_architecture", "translations": {"pt": "grafo de conhecimento", "es": "grafo de conocimiento", "fr": "graphe de connaissances"}, "relations": ["part_of:Layer_9"]},
                    "Self-Reflection": {"domain": "ai_architecture", "translations": {"pt": "autorreflexão", "es": "autorreflexión", "ja": "自己省察"}, "relations": ["validates:Translation"]},
                    "SimulStreaming": {"domain": "realtime_voice", "translations": {"pt": "SimulStreaming", "en": "SimulStreaming"}, "relations": ["uses:LocalAgreementBuffer"]},
                    "Zero-Trust": {"domain": "security", "translations": {"pt": "zero-trust", "en": "zero-trust"}, "relations": ["enforces:Ed25519", "enforces:AES-256-GCM"]},
                },
            })

    def load(self) -> dict:
        return json.loads(self.graph_path.read_text(encoding="utf-8"))

    def _save(self, data: dict) -> None:
        data["updated_at"] = datetime.now(timezone.utc).isoformat()
        self.graph_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def upsert_concept(self, concept: str, domain: str, translations: dict[str, str], relations: list[str] | None = None) -> dict:
        data = self.load()
        entry = data["concepts"].get(concept, {"domain": domain, "translations": {}, "relations": []})
        entry["domain"] = domain or entry["domain"]
        entry["translations"].update(translations)
        if relations:
            for r in relations:
                if r not in entry["relations"]:
                    entry["relations"].append(r)
        data["concepts"][concept] = entry
        self._save(data)
        return entry

    def match_concepts(self, text: str) -> list[dict]:
        data = self.load()
        low = text.lower()
        hits = []
        for cname, meta in data.get("concepts", {}).items():
            if cname.lower() in low or any(v.lower() in low for v in meta.get("translations", {}).values()):
                hits.append({"concept": cname, **meta})
        return hits

    def stats(self) -> dict:
        data = self.load()
        concepts = data.get("concepts", {})
        total_rels = sum(len(v.get("relations", [])) for v in concepts.values())
        return {
            "total_concepts": len(concepts),
            "total_relations": total_rels,
            "graph_path": str(self.graph_path),
            "updated_at": data.get("updated_at"),
        }


@dataclass
class ReflectionReport:
    quality_score: float
    passed: bool
    checks: dict[str, bool]
    issues: list[str]
    refined_text: str


class SelfReflectionRefiner:
    """Audita e refina automaticamente a tradução gerada antes da entrega final."""

    def audit_and_refine(self, source_text: str, translated_text: str) -> ReflectionReport:
        issues: list[str] = []
        refined = translated_text.strip()

        # 1. Preservação de placeholders ({var}, %s, `code`)
        src_ph = PLACEHOLDER_RE.findall(source_text)
        ph_ok = all(p in refined for p in src_ph)
        if not ph_ok:
            issues.append("placeholder_missing")

        # 2. Preservação de números
        src_nums = NUMBER_RE.findall(source_text)
        num_ok = all(n in refined for n in src_nums) if src_nums else True
        if not num_ok:
            issues.append("numeric_mismatch")

        # 3. Proporção de comprimento razoável
        ratio = len(refined) / max(1, len(source_text.strip()))
        len_ok = 0.25 <= ratio <= 4.5
        if not len_ok:
            issues.append(f"length_ratio_outlier:{ratio:.2f}")

        # 4. Não vazio e pontuação final coerente
        non_empty = len(refined) > 0
        if not non_empty:
            issues.append("empty_translation")
        elif source_text.strip().endswith((".", "!", "?")) and not refined.endswith((".", "!", "?", "。", "！", "？")):
            refined = refined + source_text.strip()[-1]

        checks = {
            "non_empty": non_empty,
            "placeholders_preserved": ph_ok,
            "numbers_preserved": num_ok,
            "length_ratio_valid": len_ok,
        }
        score = round(sum(1.0 for v in checks.values() if v) / len(checks), 4)
        return ReflectionReport(
            quality_score=score,
            passed=(score >= 0.75 and non_empty),
            checks=checks,
            issues=issues,
            refined_text=refined,
        )


class SovereignTaskPlanner:
    """Planejador estruturado que executa o pipeline cognitivo completo em 6 estágios auditáveis."""

    def __init__(self, hub, cjk_intel, kg: SovereignKnowledgeGraph) -> None:
        self.hub = hub
        self.cjk_intel = cjk_intel
        self.kg = kg
        self.refiner = SelfReflectionRefiner()

    def execute(self, text: str, src_lang: str = "auto", tgt_lang: str = "pt", domain: str = "geral") -> dict:
        t0 = time.perf_counter()
        stages = []

        # Estágio 1: Percepção Universal (CJK / Global / Código)
        det = self.cjk_intel.detect(text)
        stages.append({"stage": "1_universal_perception", "result": det["detection"]})

        # Estágio 2: Consulta ao Grafo de Conhecimento Multilíngue
        kg_hits = self.kg.match_concepts(text)
        stages.append({"stage": "2_knowledge_graph_lookup", "concepts_matched": [c["concept"] for c in kg_hits]})

        # Estágio 3: Se for código puro, preserva integridade sem traduzir sintaxe
        if det["detection"].get("tipo") == "linguagem_programacao":
            stages.append({"stage": "3_code_protection", "action": "syntax_preserved"})
            return {
                "system": "AtlasFlame AI v11.0 (Hyperion-Ascendant)",
                "mode": "code_detected_preserved",
                "source_text": text,
                "final_output": text,
                "stages": stages,
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 3),
            }

        stages.append({"stage": "3_token_and_context_guard", "placeholders": len(PLACEHOLDER_RE.findall(text)), "numbers": len(NUMBER_RE.findall(text))})

        # Estágio 4: Tradução via Hub Multi-Camadas (Memória Adaptativa + Cognitiva + 13 Motores)
        tr = self.hub.smart_translate(text, src_lang=src_lang, tgt_lang=tgt_lang, domain=domain)
        stages.append({"stage": "4_nexus_translation", "source_layer": tr.get("source_layer"), "engine": tr.get("engine_used", "adaptive_tm")})

        # Estágio 5: Auto-Crítica e Refinamento Reflexivo
        ref = self.refiner.audit_and_refine(text, tr["translated_text"])
        stages.append({"stage": "5_self_reflection", "quality_score": ref.quality_score, "passed": ref.passed, "issues": ref.issues})

        # Estágio 6: Consolidação final
        stages.append({"stage": "6_sovereign_delivery", "status": "READY"})

        return {
            "system": "AtlasFlame AI v11.0 (Hyperion-Ascendant)",
            "source_text": text,
            "final_output": ref.refined_text,
            "detected": det["detection"],
            "normalized_variant": det["normalized_variant"],
            "knowledge_graph_hits": [c["concept"] for c in kg_hits],
            "reflection": asdict(ref),
            "stages": stages,
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 3),
        }


class SystemHealthMonitor:
    """Audita a saúde estrutural das 9 camadas da AtlasFlame AI v9.0."""

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir

    def diagnose(self, hub, kg: SovereignKnowledgeGraph) -> dict:
        topo = hub.inspect_topology()
        out = self.base_dir / "output"
        checks = {
            "layer_count_9": topo["total_layers"] == 9,
            "engines_13_registered": len(topo["layers"]["layer_3_multi_engine_execution"]["registered_engines_now"]) == 13,
            "knowledge_graph_ready": kg.stats()["total_concepts"] >= 5,
            "adaptive_tm_exists": (out / "atlasflame_v7_adaptive_tm.sqlite3").exists(),
            "neural_weights_v11_exists": (out / "training" / "atlasflame_hyperion_v11.npz").exists(),
            "ed25519_manifest_exists": (out / "security" / "signed_artifacts_manifest.json").exists(),
            "continuous_progress_exists": (out / "continuous_progress_tracker.json").exists(),
            "saved_tests_report_exists": (out / "tests_saved_report.json").exists(),
        }
        healthy = sum(1 for v in checks.values() if v)
        return {
            "system": "AtlasFlame AI v11.0 (Hyperion-Ascendant)",
            "health_status": "OPTIMAL" if healthy == len(checks) else "DEGRADED_OR_INITIALIZING",
            "checks_passed": f"{healthy}/{len(checks)}",
            "checks": checks,
            "knowledge_graph": kg.stats(),
            "checked_at": datetime.now(timezone.utc).isoformat(),
        }
