from app import crear_cliente_anthropic, llamar_anthropic, obtener_configuracion_anthropic


def consultar_con_busqueda_web(pregunta: str) -> str:
    """Realiza una consulta con búsqueda web usando streaming para evitar timeouts."""
    configuracion = obtener_configuracion_anthropic()
    cliente = crear_cliente_anthropic(configuracion)
    print(f"🌐 Consultando a {configuracion.model_id} con búsqueda web activa (modo stream)...")

    response = llamar_anthropic(
        [{"role": "user", "content": pregunta}],
        tools=[
            {
                "type": "web_search_20260209",
                "name": "web_search",
                "max_uses": 3,
            }
        ],
        configuracion=configuracion,
        cliente=cliente,
    )

    # Filtramos solo los bloques de texto final
    texto_final = "".join(
        bloque.text for bloque in response.content if bloque.type == "text"
    )
    return texto_final


if __name__ == "__main__":
    consulta = "What is the latest on the Mars rover?"
    resultado = consultar_con_busqueda_web(consulta)
    print("\n🤖 Respuesta de Claude:\n" + "-" * 50)
    print(resultado)
