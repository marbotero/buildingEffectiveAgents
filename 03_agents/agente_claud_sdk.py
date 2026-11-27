import asyncio

from app import obtener_configuracion_anthropic
from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
    query,
)

async def main():
    configuracion = obtener_configuracion_anthropic()
    objetivo = (
        "Revisa qué archivos hay en este proyecto, lee 'requirements.txt' "
        "y crea un archivo nuevo llamado 'resumen_proyecto.txt' explicando "
        "brevemente qué librerías usa este proyecto."
    )

    print(f"🎯 Objetivo entregado al agente:\n{objetivo}\n" + "=" * 55)

    async for message in query(
        prompt=objetivo,
        options=ClaudeAgentOptions(
            model=configuracion.model_id,
            allowed_tools=["Glob", "Read", "Write"],
        ),
    ):
        # 1. Filtramos los mensajes generados por Claude (pensamientos, texto y llamadas a herramientas)
        if isinstance(message, AssistantMessage):
            for bloque in message.content:
                if isinstance(bloque, TextBlock):
                    print(f"\n🤖 Claude: {bloque.text}")
                elif isinstance(bloque, ToolUseBlock):
                    print(f"🛠️  [Usando herramienta: {bloque.name}]")

        # 2. Opcional: Mostrar un cierre limpio al terminar toda la ejecución
        elif isinstance(message, ResultMessage):
            print("\n" + "=" * 55)
            print("🏁 Tarea finalizada correctamente.")


if __name__ == "__main__":
    asyncio.run(main())
