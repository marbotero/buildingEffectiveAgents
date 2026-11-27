from concurrent.futures import ThreadPoolExecutor
from app import llm_call, obtener_modelo


def ejecutar_paralelo(texto_analizar: str, perspectivas: dict[str, str]) -> dict[str, str]:
    """Ejecuta múltiples llamadas independientes al LLM de forma concurrente."""
    if not perspectivas:
        return {}

    modelo = obtener_modelo()

    def procesar_tarea(item: tuple[str, str]) -> tuple[str, str]:
        nombre_area, instruccion = item
        print(f"⚡ [Paralelo] Iniciando análisis: {nombre_area}...")
        resultado = llm_call(
            prompt=texto_analizar,
            model=modelo,
            system_prompt=instruccion,
        )
        return nombre_area, resultado

    # Ejecuta todas las tareas a la vez usando hilos
    with ThreadPoolExecutor(max_workers=len(perspectivas)) as executor:
        resultados = dict(executor.map(procesar_tarea, perspectivas.items()))

    return resultados


if __name__ == "__main__":
    contrato = (
        "El proveedor entregará el software en 6 meses. Si hay retraso, pagará una multa del 1% diario. "
        "El cliente conserva todos los derechos de propiedad intelectual."
    )

    analisis_simultaneos = {
        "Riesgos Legales": "Identifica posibles riesgos legales o cláusulas abusivas en 2 líneas.",
        "Impacto Financiero": "Evalúa las consecuencias económicas y penalizaciones en 2 líneas.",
        "Resumen Ejecutivo": "Resume el acuerdo en una sola frase sencilla para directivos.",
    }

    informes = ejecutar_paralelo(contrato, analisis_simultaneos)
    print("\n🏆 RESULTADOS PARALELOS:")
    for area, texto in informes.items():
        print(f"\n--- {area} ---\n{texto}")
