import json
import os
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

import atlas_ai_8787


class ProviderTests(unittest.TestCase):
    def test_api_key_is_required_from_environment(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "ATLAS_AI_API_KEY"):
                atlas_ai_8787.translate_with_provider("hello", "pt-BR")

    def test_openai_compatible_provider_uses_environment_key(self):
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def read(self):
                return json.dumps({
                    "choices": [{"message": {"content": "Olá"}}],
                }).encode()

        with patch.dict(os.environ, {
            "ATLAS_AI_API_KEY": "test-key-not-a-secret",
            "ATLAS_AI_MODEL": "test-model",
            "ATLAS_AI_API_URL": "https://provider.invalid/v1/chat/completions",
        }, clear=True), patch("atlas_ai_8787.urllib.request.urlopen", return_value=FakeResponse()) as open_url:
            self.assertEqual(atlas_ai_8787.translate_with_provider("Hello", "pt-BR"), "Olá")

        request = open_url.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key-not-a-secret")
        self.assertEqual(json.loads(request.data)["model"], "test-model")


class ConfigurationTests(unittest.TestCase):
    def test_non_loopback_bind_requires_token_and_allowed_origin(self):
        with patch.dict(os.environ, {"ATLAS_BIND_HOST": "0.0.0.0"}, clear=True):
            with self.assertRaisesRegex(SystemExit, "ATLAS_ACCESS_TOKEN"):
                atlas_ai_8787.validate_server_config()

        with patch.dict(os.environ, {
            "ATLAS_BIND_HOST": "0.0.0.0",
            "ATLAS_ACCESS_TOKEN": "a" * 32,
        }, clear=True):
            with self.assertRaisesRegex(SystemExit, "ATLAS_ALLOWED_ORIGIN"):
                atlas_ai_8787.validate_server_config()

        with patch.dict(os.environ, {
            "ATLAS_BIND_HOST": "0.0.0.0",
            "ATLAS_ACCESS_TOKEN": "a" * 32,
            "ATLAS_ALLOWED_ORIGIN": "http://192.168.15.10:8080",
        }, clear=True):
            atlas_ai_8787.validate_server_config()


class HttpApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), atlas_ai_8787.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.env = patch.dict(os.environ, {"ATLAS_ACCESS_TOKEN": "a" * 32}, clear=False)
        cls.env.start()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def test_health_requires_token_and_returns_minimal_status(self):
        request = Request(
            f"{self.base_url}/health",
            headers={"X-Atlas-Key": "a" * 32},
        )
        with urlopen(request) as response:
            body = json.loads(response.read())
        self.assertEqual(body, {"ok": True, "modo": "atlas_ai_8787"})

    def test_post_requires_access_token(self):
        request = Request(
            f"{self.base_url}/v1/ia/ativar",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as error:
            urlopen(request)
        self.assertEqual(error.exception.code, 401)

    def test_cors_preflight_allows_only_configured_ui_origin(self):
        request = Request(
            f"{self.base_url}/v1/ia/traduzir",
            headers={"Origin": "http://192.168.15.10:8080"},
            method="OPTIONS",
        )
        with patch.dict(os.environ, {
            "ATLAS_ALLOWED_ORIGIN": "http://192.168.15.10:8080",
        }):
            with urlopen(request) as response:
                self.assertEqual(response.status, 204)
                self.assertEqual(
                    response.headers["Access-Control-Allow-Origin"],
                    "http://192.168.15.10:8080",
                )

    def test_translation_rejects_empty_text(self):
        request = Request(
            f"{self.base_url}/v1/ia/traduzir",
            data=b'{"texto":" "}',
            headers={
                "Content-Type": "application/json",
                "X-Atlas-Key": "a" * 32,
            },
            method="POST",
        )
        with self.assertRaises(HTTPError) as error:
            urlopen(request)
        self.assertEqual(error.exception.code, 400)

    def test_authenticated_translation_uses_provider_result(self):
        request = Request(
            f"{self.base_url}/v1/ia/traduzir",
            data=b'{"texto":"Hello","idioma_alvo":"pt-BR"}',
            headers={
                "Content-Type": "application/json",
                "X-Atlas-Key": "a" * 32,
            },
            method="POST",
        )
        with patch("atlas_ai_8787.translate_with_provider", return_value="Olá"):
            with urlopen(request) as response:
                body = json.loads(response.read())
        self.assertEqual(body["traducao"], "Olá")
        self.assertEqual(body["modo"], "provider")

    def test_translation_without_provider_key_returns_unavailable(self):
        request = Request(
            f"{self.base_url}/v1/ia/traduzir",
            data=b'{"texto":"Hello"}',
            headers={
                "Content-Type": "application/json",
                "X-Atlas-Key": "a" * 32,
            },
            method="POST",
        )
        with patch.dict(os.environ, {"ATLAS_AI_API_KEY": ""}):
            with self.assertRaises(HTTPError) as error:
                urlopen(request)
        self.assertEqual(error.exception.code, 503)

    def test_invalid_json_returns_client_error(self):
        request = Request(
            f"{self.base_url}/v1/ia/ativar",
            data=b"{",
            headers={
                "Content-Type": "application/json",
                "X-Atlas-Key": "a" * 32,
            },
            method="POST",
        )
        with self.assertRaises(HTTPError) as error:
            urlopen(request)
        self.assertEqual(error.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
