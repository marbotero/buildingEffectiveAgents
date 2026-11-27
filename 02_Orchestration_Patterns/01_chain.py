from app import llm_call, obtener_modelo


def ejecutar_chaining(entrada_inicial: str, pasos: list[str]) -> str:
    """Ejecuta una secuencia de prompts encadenados."""
    if not pasos:
        return entrada_inicial

    modelo = obtener_modelo()
    contexto_actual = entrada_inicial

    for i, instruccion in enumerate(pasos, 1):
        print(f"\n🔗 [Chaining - Paso {i}] Procesando...")
        contexto_actual = llm_call(
            prompt=f"Texto actual:\n{contexto_actual}",
            model=modelo,
            system_prompt=f"Cumple esta regla: {instruccion}",
        )
        print(f"Resultado Paso {i}:\n{contexto_actual}\n" + "-" * 40)

    return contexto_actual


if __name__ == "__main__":
    texto_base = "Lanzamos una nueva cafetera inteligente controlable por voz y app móvil."
    lista_pasos = [
        "Extrae 3 beneficios clave en formato de viñetas.",
        "Redacta un anuncio corto para Instagram usando esos 3 beneficios.",
        "Traduce el anuncio final al inglés manteniendo un tono comercial.",
    ]

    ejecutar_chaining(texto_base, lista_pasos)
    print("\n🎉 Cadena de procesamiento completada.")
