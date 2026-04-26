# Arquitectura: Osterwalder AI Engine v2.0

## Diagrama de Capas (Clean Architecture)

```
┌──────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER (PySide6)                   │
│   MainWindow → Tabs: Canvas | Empatía | CJM | Propuesta de Valor │
│   StateManager (Signal/Slot reactivo) ← Widgets editables        │
└────────────────────────────┬─────────────────────────────────────┘
                             │ (Invoca Casos de Uso)
┌────────────────────────────▼─────────────────────────────────────┐
│                    APPLICATION LAYER (Use Cases)                   │
│   GenerateCanvas | GenerateEmpathyMap | GenerateCJM | EditField  │
└───────────┬───────────────────────────────────────┬─────────────┘
            │ (usa interfaces del dominio)           │
┌───────────▼──────────────┐          ┌─────────────▼─────────────┐
│     DOMAIN LAYER         │          │   INFRASTRUCTURE LAYER     │
│  Entities: Canvas,       │          │   LLM: OllamaStrategy /    │
│  EmpathyMap, CJM,        │◄─────────┤        LlamaCppStrategy    │
│  ValueProposition        │          │   RAG: ChromaRepository    │
│  Interfaces: ILLMStrategy│          │   Exporters: Word / Image  │
│  IRAGRepository          │          └────────────────────────────┘
└──────────────────────────┘
```

## Patrón Strategy: Intercambio de LLM

```
ILLMStrategy (Interfaz abstracta)
       │
       ├── OllamaStrategy      → Desarrollo local (Ollama REST API)
       └── LlamaCppStrategy    → Producción (.exe, sin internet)
```

El `StateManager` recibe la estrategia activa en su constructor
(inyección de dependencias), sin que los widgets conozcan la implementación concreta.

## Flujo de Datos: Generación de Canvas

```
Usuario ingresa idea de negocio
        │
        ▼
[CanvasWidget] → trigger signal "generate_requested"
        │
        ▼
[StateManager] → invoca GenerateCanvas use case
        │
        ├──► [ChromaRepository] → recupera contexto RAG (tesis/libros)
        │
        ├──► [ILLMStrategy.generate(prompt, context)] → JSON del Canvas
        │
        └──► [StateManager.update_canvas(json)] → emite signal "canvas_updated"
                    │
                    ▼
            [CanvasWidget] → re-renderiza solo el campo modificado
```

## Flujo de Edición Selectiva (HU2)

```
Profesor edita campo "Propuesta de Valor"
        │
        ▼
[CanvasWidget] → signal "field_edit_requested(field_name, new_text)"
        │
        ▼
[StateManager] → invoca EditCanvasField use case
        │
        ├──► Construye prompt solo con el campo + contexto global actual
        ├──► [ILLMStrategy.stream(prompt, context)] → streaming token a token
        │
        └──► emit "field_updated(field_name, updated_text)" → Widget se actualiza
```
