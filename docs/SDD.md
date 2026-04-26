# Spec Driven Development (Final): "Osterwalder AI Engine v2.0"

## 1. Stack Tecnológico (Optimizado para 16GB RAM)

Para lograr un ejecutable "Plug & Play" que no dependa de internet y sea visualmente atractivo:

### Motor de IA
- **Modelo**: Qwen 3 8B Instruct (vía Ollama en desarrollo, llama-cpp-python en producción)
- **Formato de Producción**: GGUF con cuantización Q4_K_M
- **Justificación**: Consumo de ~5.5GB de RAM. Es el modelo más inteligente en su peso para seguir instrucciones de negocios y generar tablas precisas.

### Contenedor de Interfaz
- **Framework**: PySide6 (Qt for Python)
- **Estrategia**: PySide6 provee una interfaz de escritorio nativa y visualmente rica con soporte completo para widgets personalizados, layouts reactivos y temas modernos. Reemplaza al combo Streamlit+PyWebView para una experiencia de escritorio de primera clase.

### Motor de Conocimiento (RAG)
- **Base de Datos Vectorial**: ChromaDB
- **Embeddings**: Sentence-Transformers
- **Persistencia**: Los libros de UNIVIRTUAL y la tesis se entregan ya indexados en la carpeta `engine/vector_db/` para evitar tiempos de carga iniciales.

### Empaquetador
- **Herramienta**: PyInstaller
- **Modo**: `--onedir`. Permite que el archivo `.exe` sea el punto de entrada, mientras los recursos pesados (modelo y base de datos) viven en una carpeta interna.

---

## 2. Arquitectura de Software y Estructura del Proyecto

El diseño sigue el patrón de **Arquitectura Limpia (Clean Architecture)** combinado con el **Patrón de Diseño Strategy**, separando el "Cerebro" de la "Vista":

```
GPT-Negocios/
│
├── main.py                        # Punto de entrada de la aplicación
├── requirements.txt               # Dependencias del proyecto
├── requirements-dev.txt           # Dependencias de desarrollo
├── .env.example                   # Variables de entorno de ejemplo
├── build.spec                     # Configuración de PyInstaller
│
├── docs/                          # DOCUMENTACIÓN DEL PROYECTO
│   ├── SDD.md                     # Este documento
│   ├── ARCHITECTURE.md            # Diagrama y descripción de la arquitectura
│   └── API.md                     # Referencia de contratos internos
│
├── src/                           # CÓDIGO FUENTE
│   │
│   ├── domain/                    # CAPA DE DOMINIO (Entidades y Reglas de Negocio)
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── canvas.py          # Entidad: Business Model Canvas (9 bloques)
│   │   │   ├── empathy_map.py     # Entidad: Mapa de Empatía
│   │   │   ├── customer_journey.py # Entidad: Customer Journey Map
│   │   │   └── value_proposition.py # Entidad: Propuesta de Valor
│   │   └── interfaces/
│   │       ├── __init__.py
│   │       ├── i_llm_strategy.py  # Interfaz Strategy para el LLM
│   │       ├── i_rag_repository.py # Interfaz Repository para RAG
│   │       └── i_document_exporter.py # Interfaz para exportar documentos
│   │
│   ├── application/               # CAPA DE APLICACIÓN (Casos de Uso)
│   │   ├── __init__.py
│   │   └── use_cases/
│   │       ├── __init__.py
│   │       ├── generate_canvas.py     # UC: Generar Business Model Canvas
│   │       ├── generate_empathy_map.py # UC: Generar Mapa de Empatía
│   │       ├── generate_cjm.py        # UC: Generar Customer Journey Map
│   │       ├── generate_value_prop.py  # UC: Generar Propuesta de Valor
│   │       └── edit_canvas_field.py   # UC: Edición selectiva de un campo
│   │
│   ├── infrastructure/            # CAPA DE INFRAESTRUCTURA (Implementaciones)
│   │   ├── __init__.py
│   │   ├── llm/
│   │   │   ├── __init__.py
│   │   │   ├── ollama_strategy.py     # Strategy: LLM via Ollama (Desarrollo)
│   │   │   └── llamacpp_strategy.py   # Strategy: LLM via llama-cpp (Producción)
│   │   ├── rag/
│   │   │   ├── __init__.py
│   │   │   ├── chroma_repository.py   # Implementación ChromaDB
│   │   │   └── indexer.py             # Script de indexación de PDFs
│   │   └── exporters/
│   │       ├── __init__.py
│   │       ├── word_exporter.py       # Exportador a .docx (python-docx)
│   │       └── image_renderer.py      # Renderizador de Imagen (Pillow)
│   │
│   └── presentation/              # CAPA DE PRESENTACIÓN (UI con PySide6)
│       ├── __init__.py
│       ├── main_window.py         # Ventana principal con tabs
│       ├── state_manager.py       # Gestión del estado global de la aplicación
│       ├── widgets/
│       │   ├── __init__.py
│       │   ├── canvas_widget.py       # Widget: Business Model Canvas (editable)
│       │   ├── empathy_widget.py      # Widget: Mapa de Empatía (editable)
│       │   ├── cjm_widget.py          # Widget: Customer Journey Map (editable)
│       │   └── value_prop_widget.py   # Widget: Propuesta de Valor (editable)
│       ├── dialogs/
│       │   ├── __init__.py
│       │   └── export_dialog.py       # Diálogo de exportación
│       └── styles/
│           ├── theme.qss              # Estilos Qt globales (tema oscuro)
│           └── palette.py             # Paleta de colores centralizada
│
└── engine/                        # RECURSOS PESADOS (Pre-compilados)
    ├── models/
    │   └── qwen3-8b-instruct-q4_k_m.gguf  # Modelo LLM (descarga separada)
    └── vector_db/                  # Base de datos vectorial (pre-indexada)
        └── .gitkeep
```

---

## 3. Patrón Strategy: Intercambio de LLM

El núcleo del diseño es la interfaz `ILLMStrategy`. Esto permite cambiar el motor de IA sin tocar la lógica de negocio:

```python
# src/domain/interfaces/i_llm_strategy.py
from abc import ABC, abstractmethod

class ILLMStrategy(ABC):
    @abstractmethod
    def generate(self, prompt: str, context: str) -> str:
        """Genera una respuesta del LLM dado un prompt y contexto RAG."""
        pass

    @abstractmethod
    def stream(self, prompt: str, context: str):
        """Generación con streaming para UI reactiva."""
        pass
```

| Estrategia | Clase | Entorno | Backend |
|---|---|---|---|
| Desarrollo | `OllamaStrategy` | Local (dev) | Ollama REST API |
| Producción | `LlamaCppStrategy` | Ejecutable (.exe) | llama-cpp-python |

---

## 4. State Management: Pantallas Editables (HU2)

Para que el profesor pueda interactuar y modificar el modelo sin que la IA "se olvide" de lo anterior:

- **Estado Global**: `StateManager` en `src/presentation/state_manager.py` mantiene un diccionario dinámico con los 9 campos del Canvas y los cuadrantes de Empatía.
- **Edición Selectiva**: Cuando el usuario pide un cambio, el caso de uso `EditCanvasField` envía únicamente el campo modificado al LLM junto con el contexto RAG de la tesis.
- **Señales Qt**: Los widgets PySide6 usan `Signal/Slot` para actualizarse de forma reactiva sin recargar toda la interfaz.

---

## 5. Build Pipeline (El camino al .exe)

1. **Desarrollo**: Ejecutar con Ollama corriendo localmente.
   ```bash
   ollama run qwen3:8b
   python main.py
   ```

2. **Congelar el Conocimiento**: Ejecutar el script de indexado para crear `engine/vector_db/`.
   ```bash
   python src/infrastructure/rag/indexer.py --source ./docs/knowledge/
   ```

3. **Configurar Rutas Relativas**: El código apunta a `./engine/models/...` para que el `.exe` encuentre los archivos independientemente de la ubicación.

4. **Compilación Final**:
   ```bash
   pyinstaller --noconfirm --onedir --windowed --add-data "engine:engine" main.py
   ```

---

## 6. Factor de Éxito: "Warm-up & RAM Check"

El software incluirá una validación de inicio:

- **Carga en RAM**: El modelo Qwen 3 se cargará en memoria física al abrir el programa.
- **Detección de Hardware**: El software detectará la CPU disponible (ej. Ryzen 7) y asignará `n_threads` óptimos.
- **Splash Screen**: PySide6 mostrará una pantalla de carga animada mientras se inicializa el modelo.
- **RAM Check**: Validación mínima de 8GB RAM disponible antes de cargar.

---

## 7. Dependencias del Proyecto

```
# requirements.txt (Producción)
PySide6>=6.7.0
chromadb>=0.5.0
sentence-transformers>=3.0.0
llama-cpp-python>=0.2.90
python-docx>=1.1.0
Pillow>=10.0.0
pydantic>=2.0.0

# requirements-dev.txt (Desarrollo adicional)
ollama>=0.3.0
pytest>=8.0.0
black>=24.0.0
ruff>=0.4.0
```
