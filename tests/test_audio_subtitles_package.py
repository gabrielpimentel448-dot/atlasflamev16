import json
import math
import os
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from src.audio_live.atlasflame_speech_recognizer import (
    AtlasFlameSpeechRecognizer,
    SpeechConfig,
    analyze_pcm16,
    pcm16_to_wav,
)
from src.audio_live.atlasflame_unified_hub import (
    AtlasFlameUnifiedHub,
    UnifiedHubConfig,
)
from src.subtitles_auto.subtitle_automation_engine import (
    AutomatedSubtitleEngine,
    SubtitleCue,
)
from src.tv_global.atlasflame_tv_global_booster import (
    create_handler,
    validate_server_config,
)


class AudioRecognizerTests(unittest.TestCase):
    def test_silence_is_filtered_before_asr(self):
        pcm = b"\0\0" * 8000
        result = AtlasFlameSpeechRecognizer().recognize_pcm(pcm)
        self.assertFalse(result.is_speech)
        self.assertEqual(result.provider, "vad_skip")

    def test_pcm_metrics_and_wav_conversion(self):
        pcm = b"".join(
            int(12000 * math.sin(2 * math.pi * 440 * i / 16000)).to_bytes(
                2, "little", signed=True
            )
            for i in range(16000)
        )
        metrics = analyze_pcm16(pcm)
        self.assertEqual(metrics["duration_sec"], 1.0)
        self.assertGreater(metrics["rms"], 320)
        self.assertTrue(pcm16_to_wav(pcm).startswith(b"RIFF"))
        with self.assertRaises(ValueError):
            pcm16_to_wav(b"\x01")

    def test_missing_asr_backends_are_reported(self):
        pcm = b"".join(
            int(12000 * math.sin(2 * math.pi * 440 * i / 16000)).to_bytes(
                2, "little", signed=True
            )
            for i in range(8000)
        )
        recognizer = AtlasFlameSpeechRecognizer(
            SpeechConfig(provider_order=["not-a-provider"])
        )
        result = recognizer.recognize_pcm(pcm)
        self.assertEqual(result.provider, "providers_unavailable")
        self.assertIn("provider_errors", result.metrics)


class SubtitleEngineTests(unittest.TestCase):
    def test_formatting_exports_and_overlap_quality_control(self):
        engine = AutomatedSubtitleEngine()
        cues, stats = engine.calibrate_and_qc(
            [
                SubtitleCue(1, 0, 800, "Atlas Flame traduzindo fala em tempo real."),
                SubtitleCue(2, 700, 2600, "Legendas automáticas para a televisão."),
            ]
        )
        self.assertEqual(len(cues), 2)
        self.assertGreaterEqual(stats["overlaps_fixed"], 1)
        self.assertGreaterEqual(cues[1].start_ms, cues[0].end_ms + 80)
        self.assertIn(" --> ", engine.export_srt(cues))
        self.assertIn("WEBVTT", engine.export_vtt(cues))
        self.assertIn("AtlasFlameTV", engine.export_ass(cues))

    def test_rejects_non_positive_playback_speed(self):
        with self.assertRaises(ValueError):
            AutomatedSubtitleEngine().calibrate_and_qc([], speed_factor=0)


class HubTests(unittest.TestCase):
    def test_translation_uses_api_and_caches_per_target_language(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config = UnifiedHubConfig(
                target_lang="pt-BR",
                cache_db=str(Path(temp_dir) / "nested" / "translation.sqlite3"),
            )
            hub = AtlasFlameUnifiedHub(config)
            calls = []

            def fake_http(base, path, payload=None):
                calls.append((base, path, payload))
                return {"ok": True, "traducao": "Olá", "modo": "provider"}

            with patch.object(hub, "_http_json", side_effect=fake_http):
                first = hub.translate_with_ai("  Hello   world ")
                second = hub.translate_with_ai("Hello world")
            hub.tm.close()
        self.assertEqual(first["translated_text"], "Olá")
        self.assertEqual(second["engine"], "sqlite_wal_tm")
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][1], "/v1/ia/traduzir")


class BoosterSecurityTests(unittest.TestCase):
    def test_non_loopback_bind_requires_token_and_origin(self):
        with patch.dict(os.environ, {"ATLAS_ACCESS_TOKEN": "", "ATLAS_ALLOWED_ORIGIN": ""}):
            with self.assertRaises(SystemExit):
                validate_server_config("0.0.0.0", 8768)

    def test_booster_requires_token_when_configured_for_lan(self):
        environment = {
            "ATLAS_BOOSTER_HOST": "0.0.0.0",
            "ATLAS_ACCESS_TOKEN": "",
            "ATLAS_ALLOWED_ORIGIN": "http://127.0.0.1:8080",
        }
        with patch.dict(os.environ, environment, clear=False):
            server = ThreadingHTTPServer(("127.0.0.1", 0), create_handler(""))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                request = Request(f"http://127.0.0.1:{server.server_port}/status")
                with self.assertRaises(HTTPError) as error:
                    urlopen(request, timeout=2)
                self.assertEqual(error.exception.code, 401)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_authenticated_status_and_cors_preflight(self):
        token = "t" * 32
        origin = "http://192.168.1.20:8080"
        environment = {
            "ATLAS_BOOSTER_HOST": "0.0.0.0",
            "ATLAS_ACCESS_TOKEN": token,
            "ATLAS_ALLOWED_ORIGIN": origin,
        }
        with patch.dict(os.environ, environment, clear=False):
            server = ThreadingHTTPServer(("127.0.0.1", 0), create_handler(""))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base_url = f"http://127.0.0.1:{server.server_port}"
                preflight = Request(
                    base_url + "/boost",
                    method="OPTIONS",
                    headers={"Origin": origin},
                )
                with urlopen(preflight, timeout=2) as response:
                    self.assertEqual(response.status, 204)
                    self.assertEqual(response.headers["Access-Control-Allow-Origin"], origin)
                status = Request(
                    base_url + "/status",
                    headers={"X-Atlas-Key": token, "Origin": origin},
                )
                with urlopen(status, timeout=2) as response:
                    self.assertEqual(json.load(response)["ok"], True)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
