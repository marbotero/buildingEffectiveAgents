from app import obtener_modelo
from strands import Agent, tool


# 1. Herramienta con decorador @tool
@tool
def consultar_stock(producto: str) -> str:
    """Consulta las unidades disponibles de un producto en el almacén."""
    inventario = {"teclado": 15, "raton": 42, "monitor": 8}
    unidades = inventario.get(producto.lower(), 0)
    return f"Stock de {producto}: {unidades} unidades."


if __name__ == "__main__":
    agente = Agent(
        model=obtener_modelo(),
        tools=[consultar_stock],
        system_prompt="Eres un asistente de almacén conciso. Antes de dar una respuesta, utiliza tus herramientas.",
    )
    agente("¿Cuántos monitores quedan en el almacén?")
