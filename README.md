# GADY

Asistente de IA local y multiplataforma para Android y PC. El núcleo conversacional admite Ollama local y OpenAI mediante la API Responses, con enrutamiento configurable y respaldo entre proveedores.

## Requisitos

- Python 3.10 o superior.
- Ollama instalado y ejecutándose localmente para el proveedor local.
- Una clave de API de OpenAI solo si se desea usar el proveedor remoto o el respaldo hacia OpenAI.

## Instalación

Desde la raíz del repositorio:

```sh
python -m pip install -e .
cp config/settings.example.json config/settings.json
```

En Termux, instala primero Python y Ollama según la disponibilidad de tu dispositivo. El cliente de OpenAI usa la biblioteca estándar de Python y no añade dependencias obligatorias.

## Configuración de proveedores

Edita `config/settings.json`:

- `intelligence.primary_provider`: proveedor principal, `ollama` u `openai`.
- `intelligence.fallback_enabled`: activa o desactiva el respaldo.
- `intelligence.fallback_provider`: proveedor alternativo.
- `ollama`: URL local, modelo y timeout.
- `openai`: modelo, timeout y nombre de la variable de entorno que contiene la clave.

Para habilitar OpenAI, define la clave en el entorno del proceso. No guardes la clave en el archivo JSON ni en Git:

```sh
export OPENAI_API_KEY="tu_clave"
```

La clave se envía como credencial Bearer a `https://api.openai.com/v1/responses`. Las solicitudes a OpenAI pueden generar cargos en la cuenta de API, independientes de una suscripción ChatGPT.

## Ejecución

```sh
gady
```

También puedes indicar otro archivo de configuración:

```sh
gady --config config/settings.json
```

## Pruebas

Instala el paquete en modo editable y ejecuta:

```sh
python -m unittest discover -s tests -v
```

Las pruebas de proveedores usan respuestas simuladas; no requieren conexión a Ollama ni una clave real de OpenAI.

## Alcance actual

El núcleo incluye memoria conversacional SQLite, permisos iniciales, cliente Ollama, cliente OpenAI y respaldo de proveedor para generación de texto. La ejecución de herramientas, voz, automatización Android, navegación web y sistema multiagente siguen siendo subsistemas pendientes de implementación.
