import asyncio
from pathlib import Path
from app import obtener_configuracion_anthropic
from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, TextBlock, query

BASE_DIR = Path(__file__).resolve().parent


async def main():
    configuracion = obtener_configuracion_anthropic()

    # Creamos un archivo local de inventario para que el agente lo lea con su herramienta nativa 'Read'
    archivo_stock = BASE_DIR / "inventario_local.txt"
    archivo_stock.write_text("teclado: 15\nraton: 42\nmonitor: 8\n", encoding="utf-8")

    prompt = (
        f"Lee el archivo '{archivo_stock.name}' y dime cuántos monitores quedan en el almacén."
    )

    async for message in query(
        prompt=prompt,
        options=ClaudeAgentOptions(
            model=configuracion.model_id,
            cwd=str(BASE_DIR),
            allowed_tools=["Read"],  # Solo permiso de lectura nativa
        ),
    ):
        if isinstance(message, AssistantMessage):
            for bloque in message.content:
                if isinstance(bloque, TextBlock):
                    print(bloque.text)


if __name__ == "__main__":
    asyncio.run(main())
