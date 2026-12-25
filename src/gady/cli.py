"""Interfaz de línea de comandos de GADY."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from gady.core.orchestrator import GadyOrchestrator
from gady.intelligence.ollama_client import OllamaClient
from gady.intelligence.openai_client import OpenAIClient
from gady.intelligence.provider_router import ProviderRouter
from gady.memory.sqlite_store import SQLiteMemoryStore


def load_settings(path: str) -> dict:
    settings_path = Path(path)
    if not settings_path.exists():
        raise FileNotFoundError(
            f"No existe {settings_path}. Copia config/settings.example.json "
            "a config/settings.json y ajusta sus valores."
        )
    settings = json.loads(settings_path.read_text(encoding="utf-8"))
    if not isinstance(settings, dict):
        raise ValueError("La configuración debe ser un objeto JSON")
    return settings


def build_assistant(settings: dict) -> GadyOrchestrator:
    """Construye proveedores, enrutador, memoria y orquestador."""
    intelligence_settings = settings.get("intelligence", {})
    ollama_settings = settings.get("ollama", {})
    openai_settings = settings.get("openai", {})
    memory_settings = settings.get("memory", {})

    if not all(
        isinstance(section, dict)
        for section in (
            intelligence_settings,
            ollama_settings,
            openai_settings,
            memory_settings,
        )
    ):
        raise ValueError("Cada sección de configuración debe ser un objeto JSON")

    providers = {
        "ollama": OllamaClient(
            base_url=ollama_settings.get(
                "base_url", "http://127.0.0.1:11434"
            ),
            model=ollama_settings.get("model", "llama3.2:1b"),
            timeout=ollama_settings.get("timeout_seconds", 90),
        ),
        "openai": OpenAIClient(
            model=openai_settings.get("model", "gpt-5.5"),
            timeout=openai_settings.get("timeout_seconds", 60),
            api_key_env=openai_settings.get(
                "api_key_env", "OPENAI_API_KEY"
            ),
        ),
    }
    router = ProviderRouter(
        providers=providers,
        primary_provider=intelligence_settings.get(
            "primary_provider", "ollama"
        ),
        fallback_provider=intelligence_settings.get(
            "fallback_provider", "openai"
        ),
        fallback_enabled=intelligence_settings.get(
            "fallback_enabled", True
        ),
    )
    memory = SQLiteMemoryStore(
        memory_settings.get("database_path", "data/gady.sqlite3")
    )
    return GadyOrchestrator(
        ollama=router,
        memory=memory,
        max_history_messages=memory_settings.get(
            "max_history_messages", 20
        ),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Asistente GADY")
    parser.add_argument(
        "--config", default="config/settings.json",
        help="Ruta al archivo de configuración",
    )
    args = parser.parse_args()

    try:
        assistant = build_assistant(load_settings(args.config))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))

    print("GADY está listo. Escribe /salir para terminar.")
    while True:
        try:
            prompt = input("Tú: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGADY: Hasta luego.")
            break
        if prompt.lower() in {"/salir", "/exit", "/quit"}:
            print("GADY: Hasta luego.")
            break
        if not prompt:
            continue
        try:
            print(f"GADY: {assistant.respond(prompt)}")
        except (OSError, RuntimeError, ValueError) as exc:
            print(f"GADY: No pude completar la solicitud: {exc}")


if __name__ == "__main__":
    main()
