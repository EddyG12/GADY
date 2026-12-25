import json
import unittest
from unittest.mock import patch

from gady.intelligence.ollama_client import OllamaClient


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def read(self):
        return self.payload


class OllamaClientTests(unittest.TestCase):
    def test_returns_trimmed_response(self):
        client = OllamaClient()
        response = FakeResponse({"message": {"content": "  Hola  "}})
        with patch("gady.intelligence.ollama_client.urlopen", return_value=response):
            self.assertEqual(
                client.chat([{"role": "user", "content": "Hola"}]),
                "Hola",
            )

    def test_rejects_invalid_base_url(self):
        with self.assertRaises(ValueError):
            OllamaClient(base_url="file:///tmp")

    def test_rejects_empty_response(self):
        client = OllamaClient()
        response = FakeResponse({"message": {"content": " "}})
        with patch("gady.intelligence.ollama_client.urlopen", return_value=response):
            with self.assertRaisesRegex(RuntimeError, "no contiene texto"):
                client.chat([{"role": "user", "content": "Hola"}])


if __name__ == "__main__":
    unittest.main()
