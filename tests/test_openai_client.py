import json
import unittest
from unittest.mock import patch

from gady.intelligence.openai_client import OpenAIClient


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def read(self):
        return self.payload


class OpenAIClientTests(unittest.TestCase):
    def test_extracts_output_text(self):
        client = OpenAIClient(api_key="test-key")
        with patch(
            "gady.intelligence.openai_client.urlopen",
            return_value=FakeResponse({"output_text": "  Hola  "}),
        ) as request:
            answer = client.chat([{"role": "user", "content": "Hola"}])

        self.assertEqual(answer, "Hola")
        self.assertEqual(request.call_args.kwargs["timeout"], 60)
        self.assertEqual(
            request.call_args.args[0].get_header("Authorization"),
            "Bearer test-key",
        )

    def test_extracts_text_from_output_items(self):
        client = OpenAIClient(api_key="test-key")
        response = FakeResponse({
            "output": [{
                "type": "message",
                "content": [{"type": "output_text", "text": "Respuesta"}],
            }]
        })
        with patch("gady.intelligence.openai_client.urlopen", return_value=response):
            self.assertEqual(
                client.chat([{"role": "user", "content": "Hola"}]),
                "Respuesta",
            )

    def test_requires_api_key(self):
        client = OpenAIClient(api_key="")
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "No se encontró la clave"):
                client.chat([{"role": "user", "content": "Hola"}])

    def test_rejects_empty_response(self):
        client = OpenAIClient(api_key="test-key")
        with patch(
            "gady.intelligence.openai_client.urlopen",
            return_value=FakeResponse({"output": []}),
        ):
            with self.assertRaisesRegex(RuntimeError, "no devolvió contenido"):
                client.chat([{"role": "user", "content": "Hola"}])


if __name__ == "__main__":
    unittest.main()
