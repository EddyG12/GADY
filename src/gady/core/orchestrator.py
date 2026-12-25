"""Orquestador conversacional inicial."""

from gady.intelligence.base import ChatProvider
from gady.memory.sqlite_store import SQLiteMemoryStore


class GadyOrchestrator:
    def __init__(
        self,
        ollama: ChatProvider,
        memory: SQLiteMemoryStore,
        max_history_messages: int = 20,
    ) -> None:
        if max_history_messages < 1:
            raise ValueError("max_history_messages debe ser mayor que cero")
        # Se conserva el nombre del argumento para no romper integraciones existentes.
        self.ollama = ollama
        self.memory = memory
        self.max_history_messages = max_history_messages

    def respond(self, prompt: str, conversation_id: str = "default") -> str:
        prompt = prompt.strip()
        if not prompt:
            raise ValueError("El mensaje no puede estar vacío")

        history = self.memory.get_recent_messages(
            conversation_id, self.max_history_messages
        )
        messages = history + [{"role": "user", "content": prompt}]
        answer = self.ollama.chat(messages).strip()
        if not answer:
            raise RuntimeError("El proveedor devolvió una respuesta vacía")

        self.memory.add_message(conversation_id, "user", prompt)
        self.memory.add_message(conversation_id, "assistant", answer)
        return answer
