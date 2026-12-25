"""Interfaces compartidas para proveedores de inteligencia."""

from typing import Protocol


class ChatProvider(Protocol):
    """Contrato mínimo que debe cumplir un proveedor conversacional."""

    def chat(self, messages: list[dict[str, str]]) -> str:
        """Devuelve una respuesta textual para una conversación."""
        ...
