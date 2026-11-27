import json
from app import crear_cliente_anthropic, llamar_anthropic, obtener_configuracion_anthropic


# --- 1. FUNCIÓN REAL EN PYTHON ---
def calcular_impuesto(importe: float) -> float:
    """Calcula el 21% de IVA sobre un importe base."""
    return round(importe * 0.21, 2)


# --- 2. PRIMITIVA DE HERRAMIENTAS (Esquema JSON) ---
HERRAMIENTAS = [
    {
        "name": "calcular_impuesto",
        "description": "Calcula el IVA (21%) de un importe base en euros.",
        "input_schema": {
            "type": "object",
            "properties": {
                "importe": {
                    "type": "number",
                    "description": "Cantidad base en euros sobre la que calcular el impuesto.",
                }
            },
            "required": ["importe"],
        },
    }
]


# --- 3. EJECUCIÓN CON HISTORIAL Y BUCLE DE CONTROL ---
def ejecutar_agente_primitivas(consulta_usuario: str) -> str:
    configuracion = obtener_configuracion_anthropic()
    cliente = crear_cliente_anthropic(configuracion)

    # Primitiva de historial: iniciamos la conversación con el mensaje del usuario
    historial = [{"role": "user", "content": consulta_usuario}]

    while True:
        # Streaming evita el límite de diez minutos de las respuestas no stream.
        respuesta = llamar_anthropic(
            historial,
            system_prompt="Eres un asistente financiero preciso. Usa tus herramientas para hacer cálculos exactos.",
            tools=HERRAMIENTAS,
            configuracion=configuracion,
            cliente=cliente,
        )

        # Guardamos la respuesta del asistente en el historial
        historial.append({"role": "assistant", "content": respuesta.content})

        # Primitiva del bucle de control: comprobamos si Claude terminó o pidió una herramienta
        if respuesta.stop_reason != "tool_use":
            texto_final = "".join(
                bloque.text for bloque in respuesta.content if hasattr(bloque, "text")
            )
            return texto_final

        # Procesamos las herramientas solicitadas por el modelo
        resultados_herramientas = []
        for bloque in respuesta.content:
            if bloque.type == "tool_use":
                nombre_tool = bloque.name
                argumentos = bloque.input
                print(f"🛠️  [Ejecutando primitiva] {nombre_tool}({json.dumps(argumentos)})")

                if nombre_tool == "calcular_impuesto":
                    resultado = calcular_impuesto(importe=argumentos["importe"])
                else:
                    resultado = f"Error: Herramienta '{nombre_tool}' no reconocida."

                resultados_herramientas.append({
                    "type": "tool_result",
                    "tool_use_id": bloque.id,
                    "content": str(resultado),
                })

        # Devolvemos el resultado al historial para que Claude redacte la respuesta final
        historial.append({"role": "user", "content": resultados_herramientas})


# --- BLOQUE DE PRUEBA ---
if __name__ == "__main__":
    pregunta = "Tengo una factura de 350 euros sin impuestos. ¿Cuánto es el IVA y cuál sería el total a pagar?"
    
    print(f"👤 Usuario: {pregunta}\n" + "-" * 50)
    respuesta_final = ejecutar_agente_primitivas(pregunta)
    print("-" * 50 + f"\n🤖 Claude: {respuesta_final}")
