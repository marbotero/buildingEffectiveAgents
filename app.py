"""Utilidades compartidas para configurar y consultar modelos de Anthropic.

Este módulo prepara las dependencias, carga la configuración del entorno y
expone dos interfaces: una llamada directa a la API y una llamada mediante Strands.
"""

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

# La raíz del proyecto permite encontrar requirements.txt y .env aunque
# el programa se ejecute desde otro directorio.
BASE_DIR = Path(__file__).resolve().parent


def verificar_e_instalar_dependencias() -> None:
    """Comprueba si faltan librerías e instala desde requirements.txt solo si es necesario."""
    # Agrupar las importaciones necesarias ayuda a identificar de forma clara
    # qué dependencias están ausentes antes de iniciar la aplicación.
    modulos_requeridos = (
        "dotenv",
        "strands",
        "anthropic",
        "claude_agent_sdk",
        "pydantic",
        "pydantic_ai",
        "langchain_anthropic",
        "langchain_core",
        "langgraph",
    )
    faltantes = [mod for mod in modulos_requeridos if not _modulo_disponible(mod)]

    if faltantes:
        archivo_req = BASE_DIR / "requirements.txt"
        print(f"📦 Faltan dependencias ({', '.join(faltantes)}). Instalando en silencio...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--quiet", "-r", str(archivo_req)]
        )
        print("✅ Dependencias instaladas correctamente.\n")


def _modulo_disponible(nombre_modulo: str) -> bool:
    try:
        __import__(nombre_modulo)
        return True
    except ImportError:
        return False


# La comprobación se ejecuta al importar el módulo para asegurar que las
# bibliotecas usadas por los bloques siguientes estén disponibles.
verificar_e_instalar_dependencias()

from dotenv import load_dotenv
from anthropic import Anthropic
from anthropic.types import Message
from strands import Agent
from strands.models.anthropic import AnthropicModel

# override=True hace que el archivo .env del proyecto tenga prioridad sobre
# variables externas con el mismo nombre.
load_dotenv(dotenv_path=BASE_DIR / ".env", override=True)


@dataclass(frozen=True)
class ConfiguracionAnthropic:
    """Representa de forma inmutable los ajustes necesarios para Anthropic."""

    api_key: str
    model_id: str
    max_tokens: int


def obtener_configuracion_anthropic() -> ConfiguracionAnthropic:
    """Valida y devuelve la configuración común de Anthropic desde .env."""
    # Se elimina el espacio alrededor de cada valor para evitar errores de
    # configuración que serían difíciles de detectar visualmente.
    model_id = os.getenv("MODEL_ID", "").strip()
    if not model_id:
        raise ValueError("❌ Falta configurar MODEL_ID en el archivo .env (ej. claude-sonnet-4-6)")

    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if not api_key or "tu-clave" in api_key.lower() or "reemplaza" in api_key.lower():
        raise ValueError("❌ Configura una ANTHROPIC_API_KEY válida en el archivo .env")

    max_tokens_raw = os.getenv("MAX_TOKENS", "").strip()
    if not max_tokens_raw:
        raise ValueError("❌ Falta configurar MAX_TOKENS en el archivo .env (ej. MAX_TOKENS=2048)")
    try:
        max_tokens = int(max_tokens_raw)
        # El límite de salida debe ser positivo para que Anthropic pueda
        # procesar correctamente la petición.
        if max_tokens <= 0:
            raise ValueError
    except ValueError:
        raise ValueError(f"❌ MAX_TOKENS debe ser un número entero positivo, recibido: '{max_tokens_raw}'")

    return ConfiguracionAnthropic(
        api_key=api_key,
        model_id=model_id,
        max_tokens=max_tokens,
    )


def crear_cliente_anthropic(
    configuracion: ConfiguracionAnthropic | None = None,) -> Anthropic:
    """Crea un cliente Anthropic usando la configuración común del proyecto."""
    # Reutiliza la configuración recibida o la obtiene de las variables de entorno.
    config = configuracion or obtener_configuracion_anthropic()
    return Anthropic(api_key=config.api_key)


def llamar_anthropic(
    messages: list[dict[str, Any]],
    *,
    system_prompt: str | None = None,
    tools: list[dict[str, Any]] | None = None,
    configuracion: ConfiguracionAnthropic | None = None,
    cliente: Anthropic | None = None,) -> Message:
    """Envía mensajes a Anthropic por streaming y devuelve el mensaje final."""
    config = configuracion or obtener_configuracion_anthropic()
    anthropic_client = cliente or crear_cliente_anthropic(config)

    # Los parámetros opcionales solo se incluyen cuando el usuario los proporciona.
    request: dict[str, Any] = {
        "model": config.model_id,
        "max_tokens": config.max_tokens,
        "messages": messages,
    }
    if system_prompt is not None:
        request["system"] = system_prompt
    if tools is not None:
        request["tools"] = tools

    # El contexto de streaming mantiene la conexión abierta hasta obtener
    # el mensaje completo generado por el modelo.
    with anthropic_client.messages.stream(**request) as stream:
        return stream.get_final_message()


def obtener_modelo(
    configuracion: ConfiguracionAnthropic | None = None,) -> AnthropicModel:
    """Configura el modelo Strands a partir de la configuración común."""
    config = configuracion or obtener_configuracion_anthropic()
    print(f"🔌 Conectando con Anthropic ({config.model_id} | max_tokens={config.max_tokens})...")
    return AnthropicModel(
        client_args={"api_key": config.api_key},
        model_id=config.model_id,
        max_tokens=config.max_tokens,
    )


def llm_call(
    prompt: str,
    model: AnthropicModel,
    *,
    system_prompt: Optional[str] = None,) -> str:
    """Ejecuta una llamada limpia al modelo y devuelve el resultado en texto plano."""
    # El callback queda desactivado para que el resultado no genere salida
    # intermedia; cada llamada devuelve únicamente el texto final.
    agente = Agent(
        model=model,
        callback_handler=None,
        system_prompt=system_prompt,
    )
    return str(agente(prompt))
