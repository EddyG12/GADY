import unittest

from gady.intelligence.provider_router import ProviderRouter


class FakeProvider:
    def __init__(self, answer=None, error=None):
        self.answer = answer
        self.error = error
        self.calls = 0

    def chat(self, messages):
        self.calls += 1
        if self.error:
            raise RuntimeError(self.error)
        return self.answer


class ProviderRouterTests(unittest.TestCase):
    def test_uses_primary_provider(self):
        primary = FakeProvider(answer="respuesta local")
        fallback = FakeProvider(answer="respuesta nube")
        router = ProviderRouter(
            {"ollama": primary, "openai": fallback},
            "ollama",
            "openai",
        )

        self.assertEqual(router.chat([{"role": "user", "content": "Hola"}]), "respuesta local")
        self.assertEqual(router.last_provider, "ollama")
        self.assertEqual(primary.calls, 1)
        self.assertEqual(fallback.calls, 0)

    def test_uses_fallback_when_primary_fails(self):
        primary = FakeProvider(error="sin conexión")
        fallback = FakeProvider(answer="respuesta nube")
        router = ProviderRouter(
            {"ollama": primary, "openai": fallback},
            "ollama",
            "openai",
        )

        self.assertEqual(router.chat([{"role": "user", "content": "Hola"}]), "respuesta nube")
        self.assertEqual(router.last_provider, "openai")
        self.assertEqual(fallback.calls, 1)

    def test_does_not_use_fallback_when_disabled(self):
        primary = FakeProvider(error="sin conexión")
        fallback = FakeProvider(answer="respuesta nube")
        router = ProviderRouter(
            {"ollama": primary, "openai": fallback},
            "ollama",
            "openai",
            fallback_enabled=False,
        )

        with self.assertRaisesRegex(RuntimeError, "sin conexión"):
            router.chat([{"role": "user", "content": "Hola"}])
        self.assertEqual(fallback.calls, 0)

    def test_reports_both_provider_failures(self):
        router = ProviderRouter(
            {
                "ollama": FakeProvider(error="error local"),
                "openai": FakeProvider(error="error remoto"),
            },
            "ollama",
            "openai",
        )

        with self.assertRaisesRegex(RuntimeError, "Fallaron el proveedor principal"):
            router.chat([{"role": "user", "content": "Hola"}])

    def test_rejects_unknown_primary(self):
        with self.assertRaises(ValueError):
            ProviderRouter({}, "ollama")


if __name__ == "__main__":
    unittest.main()
