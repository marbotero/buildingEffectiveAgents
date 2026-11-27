from app import llm_call, obtener_modelo


def ejecutar_evaluador_optimizador(tarea: str, criterios: str, max_intentos: int = 3) -> str:
    """Genera y refina una respuesta en bucle hasta aprobar la evaluación."""
    if max_intentos < 1:
        raise ValueError("max_intentos debe ser un entero positivo.")

    modelo = obtener_modelo()
    borrador = ""
    feedback = ""

    for intento in range(1, max_intentos + 1):
        print(f"\n🔄 [Iteración {intento}/{max_intentos}] Generando solución...")

        # 1. Generador / Optimizador
        prompt_generador = f"Tarea: {tarea}"
        if feedback:
            prompt_generador += f"\n\nBorrador anterior:\n{borrador}\n\nCorrige según esta crítica:\n{feedback}"

        borrador = llm_call(
            prompt=prompt_generador,
            model=modelo,
            system_prompt="Eres un redactor experto. Entrega directamente el resultado solicitado sin introducciones.",
        )

        # 2. Evaluador
        evaluacion = llm_call(
            prompt=f"Tarea original: {tarea}\nCriterios obligatorios: {criterios}\n\nTexto a evaluar:\n{borrador}",
            model=modelo,
            system_prompt=(
                "Evalúa estrictamente si el texto cumple todos los criterios. "
                "Si cumple TODO, responde únicamente con la palabra: APROBADO. "
                "Si falla en algo, explica brevemente qué debe corregirse."
            ),
        ).strip()

        print(f"🧐 Veredicto Evaluador: {evaluacion}")

        if evaluacion.upper() == "APROBADO":
            print("✅ ¡Calidad aprobada!")
            return borrador

        feedback = evaluacion

    print("⚠️ Se alcanzó el límite de intentos. Devolviendo la mejor versión obtenida.")
    return borrador


if __name__ == "__main__":
    solicitud = "Escribe una disculpa formal a un cliente por el retraso de 48 horas en su pedido."
    reglas_calidad = (
        "1. Debe tener menos de 60 palabras. "
        "2. Debe ofrecer un código de descuento 'PERDON20'. "
        "3. No debe culpar a la empresa de transporte."
    )

    resultado_pulido = ejecutar_evaluador_optimizador(solicitud, reglas_calidad)
    print("\n🏆 VERSIÓN FINAL OPTIMIZADA:\n", resultado_pulido)
