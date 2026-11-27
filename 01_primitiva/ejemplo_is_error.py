from app import crear_cliente_anthropic, llamar_anthropic, obtener_configuracion_anthropic

# Base de datos simulada de productos
INVENTARIO = {
    "LAPTOP-PRO-15": {"stock": 12, "precio": 1450},
    "TECLADO-MEC-01": {"stock": 45, "precio": 89},
}


# 1. FUNCIÓN PYTHON QUE PUEDE FALLAR
def consultar_stock(codigo_producto: str) -> str:
    """Busca un producto por su SKU. Lanza un error si el código no existe."""
    if codigo_producto not in INVENTARIO:
        codigos_validos = ", ".join(INVENTARIO.keys())
        # Lanzamos una excepción con información útil para que el agente pueda recuperarse
        raise ValueError(
            f"El código '{codigo_producto}' no existe en el inventario. "
            f"Los códigos válidos disponibles son: [{codigos_validos}]."
        )

    datos = INVENTARIO[codigo_producto]
    return f"Producto {codigo_producto}: {datos['stock']} unidades disponibles a {datos['precio']} €."


# 2. DEFINICIÓN DE LA HERRAMIENTA
HERRAMIENTAS = [
    {
        "name": "consultar_stock",
        "description": "Consulta el stock y precio de un producto usando su código SKU.",
        "input_schema": {
            "type": "object",
            "properties": {
                "codigo_producto": {
                    "type": "string",
                    "description": "Código SKU del producto (ej. 'TECLADO-MEC-01').",
                }
            },
            "required": ["codigo_producto"],
        },
    }
]


# 3. BUCLE AGÉNTICO CON RECUPERACIÓN DE ERRORES (is_error: True)
def ejecutar_con_recuperacion(pregunta_usuario: str) -> str:
    configuracion = obtener_configuracion_anthropic()
    cliente = crear_cliente_anthropic(configuracion)

    historial = [{"role": "user", "content": pregunta_usuario}]
    turno = 1

    while True:
        print(f"\n🔄 --- Turno {turno} ---")
        respuesta = llamar_anthropic(
            historial,
            system_prompt="Eres un asistente de ventas. Consulta siempre el inventario antes de responder.",
            tools=HERRAMIENTAS,
            configuracion=configuracion,
            cliente=cliente,
        )

        historial.append({"role": "assistant", "content": respuesta.content})

        if respuesta.stop_reason != "tool_use":
            return "".join(b.text for b in respuesta.content if b.type == "text")

        resultados_turno = []
        for bloque in respuesta.content:
            if bloque.type == "tool_use":
                sku_solicitado = bloque.input["codigo_producto"]
                print(f"🛠️  Claude intenta consultar SKU: '{sku_solicitado}'")

                try:
                    # Intentamos ejecutar la función normal
                    resultado_ok = consultar_stock(sku_solicitado)
                    print(f"✅ Éxito: {resultado_ok}")

                    resultados_turno.append({
                        "type": "tool_result",
                        "tool_use_id": bloque.id,
                        "content": resultado_ok,
                        # Por defecto is_error es False (no hace falta ponerlo)
                    })

                except ValueError as error:
                    # Capturamos el fallo sin romper el programa y activamos is_error: True
                    mensaje_error = str(error)
                    print(f"❌ Fallo capturado -> Enviando is_error=True a Claude: {mensaje_error}")

                    resultados_turno.append({
                        "type": "tool_result",
                        "tool_use_id": bloque.id,
                        "is_error": True,  # <--- SEÑAL CLAVE PARA CLAUDE
                        "content": mensaje_error,
                    })

        historial.append({"role": "user", "content": resultados_turno})
        turno += 1


if __name__ == "__main__":
    # El usuario pregunta por el portátil usando un código inventado/antiguo ("PORTATIL-15")
    pregunta = "¿Cuántas unidades quedan del portátil de 15 pulgadas (código PORTATIL-15) y cuánto cuesta?"
    
    print(f"👤 Usuario: {pregunta}")
    respuesta_final = ejecutar_con_recuperacion(pregunta)
    print("\n" + "=" * 55)
    print(f"🤖 Respuesta final tras autocorregirse:\n{respuesta_final}")
