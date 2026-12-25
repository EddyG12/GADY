"""Cliente mínimo para la API Responses de OpenAI."""

from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OpenAIClient:
    API_URL = "https://api.openai.com/v1/responses"

    def __init__(
        self,
        model: str = "gpt-5.5",
        timeout: int = 60,
        api_key: str | None = None,
        api_key_env: str = "OPENAI_API_KEY",
    ) -> None:
        if not model.strip():
            raise ValueError("El modelo de OpenAI no puede estar vacío")
        if timeout < 1:
            raise ValueError("timeout debe ser mayor que cero")

        self.model = model
        self.timeout = timeout
        self.api_key = api_key or os.environ.get(api_key_env)

    def chat(self, messages: list[dict[str, str]]) -> str:
        """Envía el historial a Responses y extrae el texto generado."""
        if not self.api_key:
            raise RuntimeError(
                "No se encontró la clave de OpenAI. Configura la variable "
                "de entorno indicada en openai.api_key_env."
            )
        if not messages:
            raise ValueError("La conversación no puede estar vacía")

        payload = json.dumps({
            "model": self.model,
            "input": messages,
        }).encode("utf-8")
        request = Request(
            self.API_URL,
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"OpenAI respondió HTTP {exc.code}: {detail[:500]}"
            ) from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise RuntimeError(
                f"No se pudo completar la solicitud a OpenAI: {exc}"
            ) from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RuntimeError("OpenAI devolvió una respuesta JSON no válida") from exc

        if not isinstance(result, dict):
            raise RuntimeError("OpenAI devolvió una estructura de respuesta no válida")

        answer = result.get("output_text")
        if isinstance(answer, str) and answer.strip():
            return answer.strip()

        text_parts: list[str] = []
        output_items = result.get("output", [])
        if not isinstance(output_items, list):
            raise RuntimeError("OpenAI devolvió una lista de resultados no válida")

        for item in output_items:
            if not isinstance(item, dict) or item.get("type") != "message":
                continue
            content_items = item.get("content", [])
            if not isinstance(content_items, list):
                continue
            for content in content_items:
                if (
                    isinstance(content, dict)
                    and content.get("type") == "output_text"
                    and isinstance(content.get("text"), str)
                ):
                    text_parts.append(content["text"])

        answer = "".join(text_parts).strip()
        if not answer:
            raise RuntimeError("OpenAI no devolvió contenido textual")
        return answer
