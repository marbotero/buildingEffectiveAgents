from app import llm_call, obtener_modelo


def ejecutar_routing(consulta_usuario: str, rutas: dict[str, str]) -> str:
    """Clasifica la entrada y la dirige al prompt especializado correspondiente."""
    rutas_normalizadas = {nombre.strip().lower(): prompt for nombre, prompt in rutas.items()}
    if "general" not in rutas_normalizadas:
        raise ValueError("La configuración de rutas debe incluir una ruta 'general'.")

    modelo = obtener_modelo()
    categorias_disponibles = ", ".join(rutas_normalizadas)

    # Paso 1: Enrutador (Clasificador)
    categoria_elegida = llm_call(
        prompt=f"Consulta del cliente: {consulta_usuario}",
        model=modelo,
        system_prompt=(
            f"Clasifica la consulta en UNA de estas categorías exactas: [{categorias_disponibles}]. "
            "Responde ÚNICAMENTE con el nombre de la categoría, sin puntos ni texto adicional."
        ),
    ).strip().lower()

    print(f"🧭 [Routing] Ruta seleccionada: '{categoria_elegida}'")

    # Seleccionar el prompt especialista (o usar 'general' por defecto)
    system_especialista = rutas_normalizadas.get(
        categoria_elegida,
        rutas_normalizadas["general"],
    )

    # Paso 2: Ejecución del especialista
    return llm_call(
        prompt=consulta_usuario,
        model=modelo,
        system_prompt=system_especialista,
    )


if __name__ == "__main__":
    rutas_soporte = {
        "facturacion": "Eres experto en contabilidad y reembolsos. Responde con precisión sobre facturas y cobros.",
        "tecnico": "Eres ingeniero de soporte nivel 3. Da pasos técnicos claros para resolver fallos de software.",
        "general": "Eres un agente de atención al cliente amable y resolutivo.",
    }

    consulta = "Hola, me cobraron dos veces la suscripción mensual en mi tarjeta ayer."
    respuesta = ejecutar_routing(consulta, rutas_soporte)
    print("\n🏆 RESPUESTA DEL ESPECIALISTA:\n",respuesta)
