"""Selección de proveedor y respaldo ante fallos de disponibilidad."""

from gady.intelligence.base import ChatProvider


class ProviderRouter:
    """Enruta solicitudes a un proveedor principal y, opcionalmente, a otro."""

    def __init__(
        self,
        providers: dict[str, ChatProvider],
        primary_provider: str,
        fallback_provider: str | None = None,
        fallback_enabled: bool = True,
    ) -> None:
        if primary_provider not in providers:
            raise ValueError(f"Proveedor principal no configurado: {primary_provider}")
        if fallback_enabled and fallback_provider is not None:
            if fallback_provider not in providers:
                raise ValueError(
                    f"Proveedor de respaldo no configurado: {fallback_provider}"
                )
            if fallback_provider == primary_provider:
                raise ValueError("El proveedor principal y el respaldo deben ser distintos")

        self.providers = providers
        self.primary_provider = primary_provider
        self.fallback_provider = fallback_provider
        self.fallback_enabled = fallback_enabled
        self.last_provider: str | None = None

    def chat(self, messages: list[dict[str, str]]) -> str:
        """Intenta el proveedor principal y usa el respaldo solo ante fallos."""
        primary = self.providers[self.primary_provider]
        try:
            answer = primary.chat(messages)
            self.last_provider = self.primary_provider
            return answer
        except RuntimeError as primary_error:
            if not self.fallback_enabled or self.fallback_provider is None:
                raise

            fallback = self.providers[self.fallback_provider]
            try:
                answer = fallback.chat(messages)
            except RuntimeError as fallback_error:
                raise RuntimeError(
                    "Fallaron el proveedor principal "
                    f"({self.primary_provider}) y el de respaldo "
                    f"({self.fallback_provider}). "
                    f"Error principal: {primary_error}. "
                    f"Error de respaldo: {fallback_error}"
                ) from fallback_error

            self.last_provider = self.fallback_provider
            return answer
