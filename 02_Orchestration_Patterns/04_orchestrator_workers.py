import json
from app import llm_call, obtener_modelo


def ejecutar_orquestador_trabajadores(objetivo: str) -> str:
    """Divide una tarea compleja dinámicamente, la ejecuta por partes y sintetiza el resultado."""
    modelo = obtener_modelo()

    # 1. Orquestador: Planifica las subtareas en formato JSON
    print("🧠 [Orquestador] Planificando subtareas...")
    plan_json = llm_call(
        prompt=f"Objetivo principal: {objetivo}",
        model=modelo,
        system_prompt=(
            "Divide el objetivo en 3 subtareas concretas. Devuelve ÚNICAMENTE un array JSON válido "
            'de strings sin bloques markdown. Ejemplo: ["Subtarea 1", "Subtarea 2", "Subtarea 3"]'
        ),
    )

    # Limpieza básica por si el modelo añade etiquetas markdown
    plan_limpio = plan_json.replace("```json", "").replace("```", "").strip()
    try:
        subtareas = json.loads(plan_limpio)
    except json.JSONDecodeError as error:
        raise ValueError("El planificador no devolvió un array JSON válido.") from error
    if (
        not isinstance(subtareas, list)
        or not subtareas
        or not all(isinstance(tarea, str) and tarea.strip() for tarea in subtareas)
    ):
        raise ValueError("El plan debe ser un array no vacío de textos de subtareas.")

    # 2. Workers: Ejecutan cada subtarea planificada
    resultados_parciales = []
    for i, tarea in enumerate(subtareas, 1):
        tarea = tarea.strip()
        print(f"🛠️ [Worker {i}] Ejecutando: {tarea}")
        res = llm_call(
            prompt=f"Contexto global: {objetivo}\nTu tarea asignada: {tarea}",
            model=modelo,
            system_prompt="Eres un especialista técnico. Desarrolla únicamente tu subtarea de forma concisa.",
        )
        resultados_parciales.append(f"### {tarea}\n{res}")

    # 3. Sintetizador: Integra el trabajo de todos los workers
    print("📦 [Sintetizador] Unificando resultados...")
    trabajo_completo = "\n\n".join(resultados_parciales)
    return llm_call(
        prompt=f"Objetivo: {objetivo}\n\nBorradores de los trabajadores:\n{trabajo_completo}",
        model=modelo,
        system_prompt="Integra los borradores en un documento final coherente, profesional y bien estructurado.",
    )


if __name__ == "__main__":
    meta = "Diseñar un plan de lanzamiento de 15 días para una app de finanzas personales."
    informe_final = ejecutar_orquestador_trabajadores(meta)
    print("\n🏆 DOCUMENTO FINAL ORQUESTADO:\n", informe_final)
