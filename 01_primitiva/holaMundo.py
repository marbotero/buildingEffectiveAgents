from pathlib import Path
from app import crear_cliente_anthropic, llamar_anthropic, obtener_configuracion_anthropic
from anthropic.types import Message

BASE_DIR = Path(__file__).resolve().parent

def hola_mundo(pregunta: str) -> Message:
    """Envía una consulta sencilla y devuelve el Message completo."""
    configuracion = obtener_configuracion_anthropic()
    cliente = crear_cliente_anthropic(configuracion)
    print(f"🌐 Consultando a {configuracion.model_id} (modo stream)...")
    return llamar_anthropic(
        [{"role": "user", "content": pregunta}],
        configuracion=configuracion,
        cliente=cliente,
    )

if __name__ == "__main__":
    resultado = hola_mundo("Hello World!")

    # 1. Convertimos el objeto Pydantic de respuesta a JSON formateado con sangría
    json_crudo = resultado.to_json(indent=2)

    # 2. Guardamos el JSON en un fichero dentro de la carpeta del script
    archivo_salida = BASE_DIR / "respuesta_cruda.json"
    archivo_salida.write_text(json_crudo, encoding="utf-8")

    print("\n🤖 Respuesta cruda en JSON:\n" + "-" * 50)
    print(json_crudo)
    print("-" * 50)
    print(f"✅ Fichero guardado correctamente en: {archivo_salida}")