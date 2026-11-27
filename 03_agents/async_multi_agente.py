import asyncio
import time
from anthropic import AsyncAnthropic
from app import obtener_configuracion_anthropic

configuracion = obtener_configuracion_anthropic()
client = AsyncAnthropic(api_key=configuracion.api_key)


async def llamar_subagente(nombre_rol: str, instruccion_sistema: str, tarea: str) -> str:
    """Ejecuta una llamada aislada y asíncrona para un subagente especialista."""
    inicio = time.perf_counter()
    print(f"   [Iniciando {nombre_rol}]...")

    respuesta = await client.messages.create(
        model=configuracion.model_id,
        max_tokens=configuracion.max_tokens,
        system=instruccion_sistema,
        messages=[{"role": "user", "content": tarea}],
    )

    duracion = time.perf_counter() - inicio
    print(f"   [Finalizado {nombre_rol}] en {duracion:.2f}s")
    return "".join(b.text for b in respuesta.content if b.type == "text")


async def subagente_financiero(proyecto: str) -> str:
    return await llamar_subagente(
        nombre_rol="Analista Financiero",
        instruccion_sistema="Eres un director financiero (CFO). Evalúa costes, monetización y viabilidad en 3 puntos clave.",
        tarea=f"Evalúa financieramente este proyecto: {proyecto}",
    )


async def subagente_tecnico(proyecto: str) -> str:
    return await llamar_subagente(
        nombre_rol="Arquitecto Técnico",
        instruccion_sistema="Eres un CTO experto en nube e IA. Define la arquitectura y riesgos técnicos en 3 puntos clave.",
        tarea=f"Evalúa técnicamente este proyecto: {proyecto}",
    )


async def subagente_legal(proyecto: str) -> str:
    return await llamar_subagente(
        nombre_rol="Asesor Legal",
        instruccion_sistema="Eres un abogado experto en RGPD y regulación de IA en Europa. Señala 3 riesgos legales.",
        tarea=f"Evalúa legalmente este proyecto: {proyecto}",
    )


HERRAMIENTAS_COORDINADOR = [
    {
        "name": "evaluar_finanzas",
        "description": "Solicita al analista financiero un estudio de viabilidad y monetización.",
        "input_schema": {
            "type": "object",
            "properties": {"proyecto": {"type": "string", "description": "Descripción del proyecto a evaluar."}},
            "required": ["proyecto"],
        },
    },
    {
        "name": "evaluar_tecnologia",
        "description": "Solicita al arquitecto técnico un análisis de infraestructura y riesgos.",
        "input_schema": {
            "type": "object",
            "properties": {"proyecto": {"type": "string", "description": "Descripción del proyecto a evaluar."}},
            "required": ["proyecto"],
        },
    },
    {
        "name": "evaluar_legal",
        "description": "Solicita al asesor legal una revisión de cumplimiento normativo y privacidad.",
        "input_schema": {
            "type": "object",
            "properties": {"proyecto": {"type": "string", "description": "Descripción del proyecto a evaluar."}},
            "required": ["proyecto"],
        },
    },
]

MAPA_SUBAGENTES = {
    "evaluar_finanzas": subagente_financiero,
    "evaluar_tecnologia": subagente_tecnico,
    "evaluar_legal": subagente_legal,
}


async def ejecutar_orquestacion_asincrona(peticion_usuario: str) -> str:
    inicio_total = time.perf_counter()
    print(f"[Coordinador] Analizando petición: '{peticion_usuario}'\n")

    historial = [{"role": "user", "content": peticion_usuario}]
    system_coordinador = (
        "Eres un Comité de Inversiones. Para evaluar cualquier proyecto, debes invocar "
        "SIMULTÁNEAMENTE en un mismo turno a los tres especialistas (finanzas, tecnología y legal). "
        "Cuando recibas los tres informes, sintetiza un veredicto ejecutivo final."
    )

    while True:
        respuesta = await client.messages.create(
            model=configuracion.model_id,
            max_tokens=configuracion.max_tokens,
            system=system_coordinador,
            tools=HERRAMIENTAS_COORDINADOR,
            messages=historial,
        )

        historial.append({"role": "assistant", "content": respuesta.content})

        if respuesta.stop_reason != "tool_use":
            total_segundos = time.perf_counter() - inicio_total
            print(f"\n[Tiempo total de ejecución paralela]: {total_segundos:.2f}s")
            return "".join(b.text for b in respuesta.content if b.type == "text")

        bloques_tool = [b for b in respuesta.content if b.type == "tool_use"]
        print(f"[Coordinador] Lanzando {len(bloques_tool)} subagentes en paralelo...")

        tareas_paralelas = [
            MAPA_SUBAGENTES[bloque.name](**bloque.input) for bloque in bloques_tool
        ]
        resultados_paralelos = await asyncio.gather(*tareas_paralelas)

        mensajes_resultados = [
            {
                "type": "tool_result",
                "tool_use_id": bloque.id,
                "content": resultado,
            }
            for bloque, resultado in zip(bloques_tool, resultados_paralelos)
        ]

        historial.append({"role": "user", "content": mensajes_resultados})


if __name__ == "__main__":
    idea = "Plataforma SaaS B2B que analiza contratos médicos con IA para detectar errores de facturación."
    veredicto = asyncio.run(ejecutar_orquestacion_asincrona(idea))
    print("\n" + "=" * 60)
    print("VEREDICTO FINAL DEL COORDINADOR:\n")
    print(veredicto)
