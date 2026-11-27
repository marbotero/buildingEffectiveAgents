from app import obtener_configuracion_anthropic
from typing import Annotated, TypedDict
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition


# 1. Definición de la herramienta
@tool
def consultar_stock(producto: str) -> str:
    """Consulta las unidades disponibles de un producto en el almacén."""
    inventario = {"teclado": 15, "raton": 42, "monitor": 8}
    return f"Stock de {producto}: {inventario.get(producto.lower(), 0)} unidades."


# 2. Definición del Estado del Grafo
class State(TypedDict):
    messages: Annotated[list, add_messages]


# 3. Configuración del modelo y construcción del Grafo
configuracion = obtener_configuracion_anthropic()
llm = ChatAnthropic(
    model=configuracion.model_id,
    max_tokens=configuracion.max_tokens,
    api_key=configuracion.api_key,
)
llm_con_tools = llm.bind_tools([consultar_stock])


def nodo_agente(state: State):
    return {"messages": [llm_con_tools.invoke(state["messages"])]}


grafo = StateGraph(State)
grafo.add_node("agente", nodo_agente)
grafo.add_node("tools", ToolNode([consultar_stock]))

grafo.add_edge(START, "agente")
grafo.add_conditional_edges("agente", tools_condition)  # Decide si va a herramientas o termina
grafo.add_edge("tools", "agente")  # Vuelve al agente tras usar la herramienta

app = grafo.compile()

if __name__ == "__main__":
    salida = app.invoke({"messages": [("user", "¿Cuántos monitores quedan en el almacén?")]})
    print(salida["messages"][-1].content)
