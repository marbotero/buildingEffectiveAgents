from pathlib import Path
from app import crear_cliente_anthropic, llamar_anthropic, obtener_configuracion_anthropic
from anthropic.types import Message

BASE_DIR = Path(__file__).resolve().parent


def consultar_con_herramienta(pregunta: str) -> Message:
    """Envía una consulta con una herramienta disponible y devuelve el Message crudo."""
    configuracion = obtener_configuracion_anthropic()
    cliente = crear_cliente_anthropic(configuracion)

    # Definimos una herramienta sencilla para forzar que Claude la solicite
    herramientas = [
        {
            "name": "obtener_clima",
            "description": "Obtiene la temperatura actual y el estado del tiempo en una ciudad.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "ciudad": {
                        "type": "string",
                        "description": "Nombre de la ciudad, por ejemplo: Madrid, España",
                    },
                    "unidad": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "Unidad de temperatura preferida.",
                    },
                },
                "required": ["ciudad"],
            },
        }
    ]

    print(f"🌐 Consultando a {configuracion.model_id} con herramienta 'obtener_clima'...")
    return llamar_anthropic(
        [{"role": "user", "content": pregunta}],
        tools=herramientas,
        configuracion=configuracion,
        cliente=cliente,
    )


if __name__ == "__main__":
    # Hacemos una pregunta que obligue al modelo a invocar la herramienta
    resultado = consultar_con_herramienta("¿Qué tiempo hace hoy en Benalmádena en grados celsius?")

    # Convertimos el objeto Message completo a JSON legible
    json_crudo = resultado.to_json(indent=2)

    archivo_salida = BASE_DIR / "respuesta_tool_use.json"
    archivo_salida.write_text(json_crudo, encoding="utf-8")

    print("\n🛠️ Respuesta cruda con tool_use en JSON:\n" + "-" * 50)
    print(json_crudo)
    print("-" * 50)
    print(f"✅ Fichero guardado correctamente en: {archivo_salida}")
