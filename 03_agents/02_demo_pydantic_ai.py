from app import obtener_configuracion_anthropic
from pydantic import BaseModel
from pydantic_ai import Agent


# 1. Definimos el esquema estricto de la respuesta final
class RespuestaInventario(BaseModel):
    producto: str
    unidades: int
    mensaje_cliente: str


# 2. Creamos el agente indicando el proveedor y el tipo de salida (output_type)
configuracion = obtener_configuracion_anthropic()
model_name = f"anthropic:{configuracion.model_id}"
agente = Agent(
    model_name,
    output_type=RespuestaInventario,
    model_settings={"max_tokens": configuracion.max_tokens},
    system_prompt="Eres un asistente de almacén. Consulta el stock antes de responder.",
)


# 3. Registramos la herramienta con tipado estricto
@agente.tool_plain
def consultar_stock(producto: str) -> int:
    """Devuelve el número entero de unidades disponibles de un producto."""
    inventario = {"teclado": 15, "raton": 42, "monitor": 8}
    return inventario.get(producto.lower(), 0)


if __name__ == "__main__":
    resultado = agente.run_sync("¿Cuántos monitores quedan en el almacén?")
    # resultado.output es un objeto Python validado, no un texto libre
    print("Objeto validado:", resultado.output)
    print("Mensaje final:", resultado.output.mensaje_cliente)
