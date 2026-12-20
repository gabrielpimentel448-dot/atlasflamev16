"""
AtlasFlame Always-On Runtime Daemon & Watchdog Supervisor (v4.0 Ignis-Aegis):
Mantém a IA AtlasFlame viva, ativa, autocurável e em auto-evolução contínua 24/7:
  - Supervisiona workers críticos (Watch-Folder, Auto-Evolution, Manutenção SQLite WAL e Web Studio)
  - Auto-Recuperação (Watchdog): detecta qualquer worker morto/falho e reinicia automaticamente
  - Auto-Treinamento Contínuo em Background: quando novos pares são aprendidos (ou por intervalo),
    dispara um ciclo de auto-evolução seguro com Promotion Gate sem interromper traduções ao vivo
  - Heartbeat contínuo no LiveEventBus + persistência do estado vivo em `output/runtime_state.json`
"""

from __future__ import annotations

import json
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from atlasflame.core.folder_watcher import AtlasFlameWatchFolder
from atlasflame.core.live_event_bus import LiveEventBus
from atlasflame.engines.orchestrator import AtlasFlameOrchestrator
from atlasflame.neural.pytorch_trainer import collect_parallel_pairs
from atlasflame.neural.self_trainer import AtlasFlameSelfEvolutionTrainer


class AtlasFlameAlwaysOnDaemon:
    def __init__(
        self,
        orchestrator: AtlasFlameOrchestrator,
        base_dir: Path,
        cfg: dict,
        event_bus: LiveEventBus | None = None,
        web_server=None,
        artifact_signer=None,
    ) -> None:
        self.orchestrator = orchestrator
        self.base_dir = base_dir
        self.cfg = cfg
        self.event_bus = event_bus or LiveEventBus()
        self.web_server = web_server
        self.artifact_signer = artifact_signer

        dcfg = cfg.get("daemon", {})
        self.heartbeat_sec = max(0.2, float(dcfg.get("heartbeat_interval_sec", 5.0)))
        self.watch_poll_sec = max(0.2, float(cfg.get("watch_folder", {}).get("poll_interval_sec", 2.0)))
        self.auto_evolve_enabled = bool(dcfg.get("auto_evolve_enabled", True))
        self.auto_evolve_interval_sec = max(5.0, float(dcfg.get("auto_evolve_interval_sec", 1800.0)))
        self.auto_evolve_min_new_pairs = max(1, int(dcfg.get("auto_evolve_min_new_pairs", 3)))
        self.state_path = base_dir / dcfg.get("state_path", "output/runtime_state.json")

        wcfg = cfg.get("watch_folder", {})
        self.watcher = AtlasFlameWatchFolder(
            orchestrator=orchestrator,
            inbox_dir=base_dir / wcfg.get("inbox_dir", "inbox"),
            outbox_dir=base_dir / wcfg.get("outbox_dir", "outbox"),
            bilingual=bool(wcfg.get("bilingual", False)),
        )

        self._stop_event = threading.Event()
        self._workers: dict[str, tuple[Callable[[], None], threading.Thread | None]] = {}
        self._lock = threading.Lock()
        self._started_at = 0.0
        self._last_learned_seen = 0
        self._last_evolve_ts = 0.0

        self.health = {
            "status": "INITIALIZING",
            "ai_name": "AtlasFlame AI v4.0 (Ignis-Aegis)",
            "started_at_utc": "",
            "uptime_sec": 0.0,
            "heartbeats": 0,
            "worker_restarts": 0,
            "watch_files_processed": 0,
            "auto_evolutions_run": 0,
            "last_heartbeat_utc": "",
            "workers_alive": {},
        }

    def register_worker(self, name: str, target: Callable[[], None]) -> None:
        with self._lock:
            self._workers[name] = (target, None)

    def _spawn_worker(self, name: str, target: Callable[[], None]) -> threading.Thread:
        def _guarded() -> None:
            try:
                target()
            except Exception as exc:
                self.event_bus.publish("worker_crash", {"worker": name, "error": str(exc)})

        th = threading.Thread(target=_guarded, name=f"AtlasFlame-{name}", daemon=True)
        th.start()
        return th

    def _watch_folder_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                items = self.watcher.scan_once()
                if items:
                    with self._lock:
                        self.health["watch_files_processed"] += len(items)
                    self.event_bus.publish("watch_folder", {"processed": items})
            except Exception as exc:
                self.event_bus.publish("watch_error", {"error": str(exc)})
            self._stop_event.wait(self.watch_poll_sec)

    def _auto_evolution_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                if self.auto_evolve_enabled and self.orchestrator.neural_engine:
                    learned_now = int(self.orchestrator.stats.get("learned_pairs", 0))
                    due_by_learning = (learned_now - self._last_learned_seen) >= self.auto_evolve_min_new_pairs
                    due_by_time = (time.time() - self._last_evolve_ts) >= self.auto_evolve_interval_sec
                    if due_by_learning or (self._last_evolve_ts > 0 and due_by_time):
                        self.trigger_evolution_cycle(generations=2, epochs_per_gen=15)
                        self._last_learned_seen = learned_now
            except Exception as exc:
                self.event_bus.publish("evolution_error", {"error": str(exc)})
            self._stop_event.wait(min(5.0, self.heartbeat_sec * 2))

    def trigger_evolution_cycle(self, generations: int = 2, epochs_per_gen: int = 20) -> dict:
        ncfg = self.cfg["neural"]
        pairs = collect_parallel_pairs(
            corpus_seed_path=self.base_dir / ncfg["corpus_seed_path"],
            user_memory_path=self.base_dir / ncfg["user_memory_path"],
            sqlite_cache_path=self.base_dir / self.cfg["engine"]["cache_db"],
        )
        eng = self.orchestrator.neural_engine
        if not eng:
            return {"evolved": False, "reason": "Motor neural ausente."}

        trainer = AtlasFlameSelfEvolutionTrainer(eng.tokenizer, eng.transformer)
        ckpt_path = self.base_dir / ncfg.get("weights_path", "output/training/atlasflame_ignis_v4.npz")
        hist_path = self.base_dir / ncfg.get("evolution_history_path", "output/training/evolution_history.json")
        res = trainer.evolve(
            base_pairs=pairs,
            generations=generations,
            epochs_per_gen=epochs_per_gen,
            save_checkpoint=ckpt_path,
            vocab_save_path=self.base_dir / ncfg["vocab_path"],
            history_path=hist_path,
            retrain_bpe=False,
        )
        eng.load_weights(ckpt_path)
        eng.memory.rebuild_index()
        if self.artifact_signer:
            self.artifact_signer.sign_files(
                self.base_dir,
                [ckpt_path, self.base_dir / "atlasflame_config.json"] + list((self.base_dir / "atlasflame" / "plugins").glob("custom_*.py")),
            )

        with self._lock:
            self.health["auto_evolutions_run"] += 1
            self._last_evolve_ts = time.time()
        self.event_bus.publish("evolution_complete", {
            "recall_at_1": res.get("final_champion_eval", {}).get("recall_at_1_pct"),
            "loss": res.get("final_champion_eval", {}).get("loss"),
        })
        return res

    def _watchdog_tick(self) -> None:
        now = time.time()
        with self._lock:
            alive_map: dict[str, bool] = {}
            for name, (target, th) in list(self._workers.items()):
                if th is None or not th.is_alive():
                    new_th = self._spawn_worker(name, target)
                    self._workers[name] = (target, new_th)
                    if th is not None:
                        self.health["worker_restarts"] += 1
                        self.event_bus.publish("watchdog_restart", {"worker": name, "restarts": self.health["worker_restarts"]})
                    alive_map[name] = new_th.is_alive()
                else:
                    alive_map[name] = True

            self.health["status"] = "ALIVE"
            self.health["uptime_sec"] = round(now - self._started_at, 2)
            self.health["heartbeats"] += 1
            self.health["last_heartbeat_utc"] = datetime.now(timezone.utc).isoformat()
            self.health["workers_alive"] = alive_map
            snapshot = dict(self.health)

        # Manutenção leve SQLite WAL
        if self.orchestrator.cache:
            try:
                self.orchestrator.cache.conn.execute("PRAGMA wal_checkpoint(PASSIVE)")
            except Exception:
                pass

        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
        self.event_bus.publish("heartbeat", snapshot)

    def start(self) -> None:
        self._stop_event.clear()
        self._started_at = time.time()
        self._last_evolve_ts = self._started_at
        self.health["started_at_utc"] = datetime.now(timezone.utc).isoformat()

        if "watch_folder" not in self._workers:
            self.register_worker("watch_folder", self._watch_folder_loop)
        if "auto_evolution" not in self._workers:
            self.register_worker("auto_evolution", self._auto_evolution_loop)

        if self.web_server:
            self.web_server.start()

        self._watchdog_thread = threading.Thread(target=self._watchdog_loop, name="AtlasFlame-Watchdog", daemon=True)
        self._watchdog_thread.start()

    def _watchdog_loop(self) -> None:
        while not self._stop_event.is_set():
            self._watchdog_tick()
            self._stop_event.wait(self.heartbeat_sec)

    def run_blocking(self, duration_sec: float | None = None) -> dict:
        self.start()
        deadline = (time.time() + duration_sec) if duration_sec else None
        try:
            while not self._stop_event.is_set():
                if deadline and time.time() >= deadline:
                    break
                time.sleep(0.15)
        except KeyboardInterrupt:
            pass
        finally:
            self.stop()
        return self.get_health()

    def stop(self) -> None:
        self._stop_event.set()
        if self.web_server:
            try:
                self.web_server.stop()
            except Exception:
                pass
        with self._lock:
            self.health["status"] = "STOPPED"
            snap = dict(self.health)
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(json.dumps(snap, ensure_ascii=False, indent=2), encoding="utf-8")

    def get_health(self) -> dict:
        with self._lock:
            return dict(self.health)
