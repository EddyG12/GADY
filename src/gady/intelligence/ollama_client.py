"""Cliente HTTP mínimo para la API local de Ollama."""

from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OllamaClient:
    def __init__(
        self,
        base_url: str = "http://127.0.0.1:11434",
        model: str = "llama3.2:1b",
        timeout: int = 90,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def chat(self, messages: list[dict[str, str]]) -> str:
        payload = json.dumps({
            "model": self.model,
            "messages": messages,
            "stream": False,
        }).encode("utf-8")
        request = Request(
            f"{self.base_url}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Ollama respondió HTTP {exc.code}: {detail}") from exc
        except URLError as exc:
            raise RuntimeError(
                f"No se pudo conectar con Ollama en {self.base_url}: {exc.reason}"
            ) from exc
        except TimeoutError as exc:
            raise RuntimeError("La conexión con Ollama agotó el tiempo de espera") from exc

        message = result.get("message", {})
        content = message.get("content")
        if not isinstance(content, str):
            raise RuntimeError("La respuesta de Ollama no contiene texto válido")
        return content
