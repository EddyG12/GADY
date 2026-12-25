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
        if not base_url.startswith(("http://", "https://")):
            raise ValueError("base_url debe usar HTTP o HTTPS")
        if not model.strip():
            raise ValueError("El modelo de Ollama no puede estar vacío")
        if timeout < 1:
            raise ValueError("timeout debe ser mayor que cero")

        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def chat(self, messages: list[dict[str, str]]) -> str:
        if not messages:
            raise ValueError("La conversación no puede estar vacía")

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
            raise RuntimeError(
                f"Ollama respondió HTTP {exc.code}: {detail[:500]}"
            ) from exc
        except URLError as exc:
            raise RuntimeError(
                f"No se pudo conectar con Ollama en {self.base_url}: {exc.reason}"
            ) from exc
        except (TimeoutError, OSError) as exc:
            raise RuntimeError(
                "La conexión con Ollama falló o agotó el tiempo de espera"
            ) from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RuntimeError("Ollama devolvió una respuesta JSON no válida") from exc

        if not isinstance(result, dict):
            raise RuntimeError("Ollama devolvió una estructura de respuesta no válida")

        message = result.get("message", {})
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("La respuesta de Ollama no contiene texto válido")
        return content.strip()
