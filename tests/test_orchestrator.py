import unittest

from gady.core.orchestrator import GadyOrchestrator
from gady.memory.sqlite_store import SQLiteMemoryStore


class FakeProvider:
    def __init__(self, answer):
        self.answer = answer
        self.messages = None

    def chat(self, messages):
        self.messages = messages
        return self.answer


class OrchestratorTests(unittest.TestCase):
    def test_uses_provider_and_persists_conversation(self):
        memory = SQLiteMemoryStore(":memory:")
        provider = FakeProvider("  Hola  ")
        assistant = GadyOrchestrator(provider, memory)

        self.assertEqual(assistant.respond("  Buenas  "), "Hola")
        self.assertEqual(
            provider.messages,
            [{"role": "user", "content": "Buenas"}],
        )
        self.assertEqual(
            memory.get_recent_messages("default"),
            [
                {"role": "user", "content": "Buenas"},
                {"role": "assistant", "content": "Hola"},
            ],
        )

    def test_does_not_persist_failed_generation(self):
        memory = SQLiteMemoryStore(":memory:")

        class FailingProvider:
            def chat(self, messages):
                raise RuntimeError("provider unavailable")

        assistant = GadyOrchestrator(FailingProvider(), memory)
        with self.assertRaises(RuntimeError):
            assistant.respond("Hola")
        self.assertEqual(memory.get_recent_messages("default"), [])

    def test_rejects_empty_prompt(self):
        assistant = GadyOrchestrator(
            FakeProvider("unused"),
            SQLiteMemoryStore(":memory:"),
        )
        with self.assertRaises(ValueError):
            assistant.respond("  ")


if __name__ == "__main__":
    unittest.main()
