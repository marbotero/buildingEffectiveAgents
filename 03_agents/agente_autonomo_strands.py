from pathlib import Path
from app import obtener_modelo
from strands import Agent, tool


# 1. DEFINICIÓN DE HERRAMIENTAS (Las "manos" del agente)
@tool
def listar_archivos() -> str:
    """Lista todos los archivos disponibles en la carpeta actual del proyecto."""
    archivos = [f.name for f in Path(".").iterdir() if f.is_file()]
    return f"Archivos encontrados: {', '.join(archivos)}"


@tool
def leer_archivo(nombre_archivo: str) -> str:
    """Lee y devuelve el contenido completo de un archivo de texto o código."""
    ruta = Path(nombre_archivo)
    if not ruta.exists():
        return f"Error: El archivo '{nombre_archivo}' no existe."
    return ruta.read_text(encoding="utf-8")


@tool
def guardar_archivo(nombre_archivo: str, contenido: str) -> str:
    """Crea o sobrescribe un archivo con el contenido proporcionado."""
    Path(nombre_archivo).write_text(contenido, encoding="utf-8")
    return f"✅ Archivo '{nombre_archivo}' guardado correctamente."


# 2. EJECUCIÓN DEL AGENTE AUTÓNOMO
if __name__ == "__main__":
    modelo = obtener_modelo()

    # Creamos el agente y le entregamos su caja de herramientas
    agente_programador = Agent(
        model=modelo,
        tools=[listar_archivos, leer_archivo, guardar_archivo],
        system_prompt=(
            "Eres un ingeniero de software autónomo. Usa tus herramientas para inspeccionar "
            "el proyecto, resolver la petición del usuario y verificar tu trabajo."
        ),
    )

    # Le damos una meta abierta (NO le decimos qué archivos existen ni qué pasos seguir)
    objetivo = (
        "Revisa qué archivos hay en este proyecto, lee 'requirements.txt' "
        "y crea un archivo nuevo llamado 'resumen_proyecto.txt' explicando brevemente qué librerías usa este proyecto."
    )

    print(f"🎯 Objetivo entregado al agente:\n{objetivo}\n" + "=" * 50)
    
    # El agente iniciará su propio bucle de pensamiento y ejecución
    respuesta_final = agente_programador(objetivo)
    
    print("\n" + "=" * 50)
