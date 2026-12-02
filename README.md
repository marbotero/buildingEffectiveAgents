# Arquitectura del Proyecto: Building Effective Agents

Este repositorio organiza los distintos enfoques para construir sistemas con Inteligencia Artificial siguiendo la guía de ingeniería de **Anthropic** (*Building Effective Agents Cookbook*), separando las **primitivas puras**, los **flujos de trabajo (workflows)** y los **agentes autónomos**.

---

## 📂 Estructura Recomendada de Carpetas

```text
buildingEffectiveAgents/
├── .env                         # Variables de entorno privadas (API Keys, MODEL_ID, MAX_TOKENS)
├── .env.example                 # Plantilla de configuración sin datos sensibles
├── .gitignore                   # Exclusiones de Git (.env, .venv/, __pycache__/)
├── requirements.txt             # Dependencias del proyecto
├── README.md                    # Guía de instalación y puesta en marcha
├── app.py                       # Módulo central de conexión, validación y llamadas (Strands)
│
├── 01_primitiva/                # Nivel 1: Llamadas directas sin frameworks (SDK base 'anthropic')
│   ├── ejemplo_is_error.py
│   ├── holaMundo.py
│   ├── plantilla_primitivas.py  # Historial, herramientas JSON y bucle de control
│   ├── uso_herramientas.py
│   └── busqueda_web.py          # Herramienta nativa web_search
│
├── 02_Orchestration_Patterns/   # Nivel 2: Flujos deterministas donde el código Python controla los pasos
│   ├── 01_chain.py              # Secuencia lineal: la salida de un paso alimenta al siguiente
│   ├── 02_routing.py            # Clasificación de entrada y envío a un prompt especialista
│   ├── 03_parallelisation.py    # Ejecución concurrente con ThreadPoolExecutor
│   ├── 04_orchestrator_workers.py # Planificador dinámico + Workers + Sintetizador final
│   └── 05_evaluator_optimizer.py # Bucle de generación y crítica hasta aprobar criterios de calidad
│
└── 03_agents/                   # Nivel 3: Sistemas autónomos donde el modelo decide qué herramientas usar
    ├── 01_demo_strands.py
    ├── 02_demo_pydantic_ai.py
    ├── 03_demo_langgraph.py
    ├── 04_demo_claude_sdk.py
    ├── agente_autonomo_strands.py
    ├── agente_claud_sdk.py
    └── async_multi_agente.py    # Comité de subagentes en paralelo con AsyncAnthropic
```

`app.py` carga `.env` desde la raíz, valida la configuración Anthropic, crea el cliente y el modelo Strands, y ofrece `llamar_anthropic()` y `llm_call()` para reutilizar las llamadas. Si faltan módulos requeridos, instala `requirements.txt`.

---

## 🧠 Mapa Conceptual de Niveles y Herramientas

| Nivel / Carpeta | Librería Principal | Quién tiene el control | Cuándo utilizarlo |
| :--- | :--- | :--- | :--- |
| **`01_primitiva/`** | `anthropic` (SDK puro) | **Tu código Python** (100% explícito) | Para aprender cómo funciona la API por debajo, depurar errores sin capas ocultas o usar herramientas del servidor (`web_search`). |
| **`02_Orchestration_Patterns/`** | `strands-agents` (vía `app.py`) | **Tu código Python** (`for`, `if`, hilos) | Tareas predecibles con pasos conocidos de antemano (traducir, resumir, clasificar tickets, auditar contratos). |
| **`03_agents/`** | Strands, Pydantic AI, LangGraph, Claude Agent SDK o `AsyncAnthropic` | **El Modelo de IA** (Bucle autónomo) | Tareas abiertas donde no se sabe de antemano cuántos pasos ni qué herramientas harán falta para llegar a la meta. |

---

## Requisitos e instalación

- Python 3.10 o posterior.
- Una clave API de Anthropic de la [Consola de Anthropic](https://console.anthropic.com/).

Desde PowerShell, en la raíz del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Configuración

Si todavía no tienes `.env`, crea una copia de la plantilla:

```powershell
Copy-Item .env.example .env
```

Configura estos valores en `.env`; usa una clave real solo allí, nunca en `.env.example`:

```env
ANTHROPIC_API_KEY=tu-clave-api-de-anthropic
MODEL_ID=claude-haiku-5-5
MAX_TOKENS=1024
```

`MAX_TOKENS` debe ser un entero positivo y limita los tokens generados en cada llamada. Si aparece `MaxTokensReachedException`, ajusta el valor al tamaño necesario, dentro del límite admitido por el modelo elegido, o pide una respuesta más breve. `.gitignore` excluye `.env`.

## Ejecución

Ejecuta los comandos desde la raíz del proyecto con el entorno virtual activado. La opción `-m` ejecuta cada script como módulo del paquete, de modo que pueda importar `app.py` desde la raíz:

```powershell
python -m 01_primitiva.plantilla_primitivas
python -m 01_primitiva.ejemplo_is_error
python -m 01_primitiva.holaMundo
python -m 01_primitiva.uso_herramientas
python -m 01_primitiva.busqueda_web
python -m 02_Orchestration_Patterns.01_chain
python -m 02_Orchestration_Patterns.02_routing
python -m 02_Orchestration_Patterns.03_parallelisation
python -m 02_Orchestration_Patterns.04_orchestrator_workers
python -m 02_Orchestration_Patterns.05_evaluator_optimizer
python -m 03_agents.01_demo_strands
python -m 03_agents.02_demo_pydantic_ai
python -m 03_agents.03_demo_langgraph
python -m 03_agents.04_demo_claude_sdk
python -m 03_agents.agente_autonomo_strands
python -m 03_agents.agente_claud_sdk
python -m 03_agents.async_multi_agente
```

Algunos scripts crean o modifican ficheros en el proyecto: `01_primitiva.holaMundo` y `01_primitiva.uso_herramientas` guardan respuestas en JSON, `03_agents.04_demo_claude_sdk` escribe `inventario_local.txt`, y `03_agents.agente_autonomo_strands` y `03_agents.agente_claud_sdk` pueden crear `resumen_proyecto.txt`.

## 🛡️ Reglas de Diseño Aplicadas en el Proyecto

1. **Primitivas primero, frameworks después:** Se domina primero `client.messages.create` y el ciclo `tool_use` / `tool_result` antes de delegar la abstracción a Strands o Claude Agent SDK.
2. **System Prompt vs. Hooks/Guardrails:**
   * *System Prompt (Guía blanda):* Define el rol, tono y formato deseado.
   * *Código Python / Parámetros (Determinista):* Impone límites estrictos que **deben** cumplirse siempre (validación de `.env`, `max_uses` en búsquedas web o restricciones de rutas de archivos).
3. **Aislamiento de contexto:** Cada paso en los *workflows* instancia su propio agente limpio para evitar que el historial de pasos anteriores contamine la nueva instrucción.

Sobre la escritura de ficheros, los agentes de `03_agents/` con herramientas de escritura no tienen restricciones de ruta propias; ejecútalos desde una carpeta de trabajo que puedas revisar.

## Solución de problemas

- **Falta `ANTHROPIC_API_KEY`, `MODEL_ID` o `MAX_TOKENS`:** comprueba que `.env` exista en la raíz y tenga los tres valores.
- **`MaxTokensReachedException`:** la respuesta excedió el límite de salida configurado; sube `MAX_TOKENS` dentro del máximo del modelo o solicita una respuesta más corta.
- **`ValueError: El planificador no devolvió un array JSON válido` en Orchestrator-Workers:** el modelo puede no respetar el formato JSON pedido; revisa la respuesta del planificador.
- **Problemas con la clave API:** comprueba su validez. Si una clave se expuso, revócala y genera otra.
