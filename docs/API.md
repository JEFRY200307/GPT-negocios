# API Interna: Contratos entre Capas

## ILLMStrategy

```python
class ILLMStrategy(ABC):
    def generate(self, prompt: str, context: str) -> str: ...
    def stream(self, prompt: str, context: str) -> Iterator[str]: ...
    def is_available(self) -> bool: ...
```

## IRAGRepository

```python
class IRAGRepository(ABC):
    def query(self, query_text: str, n_results: int = 5) -> list[str]: ...
    def index_document(self, path: str, metadata: dict) -> None: ...
```

## IDocumentExporter

```python
class IDocumentExporter(ABC):
    def export(self, canvas: Canvas, filepath: str) -> None: ...
```

## Entidades del Dominio

### Canvas (9 bloques del Business Model Canvas)
```python
@dataclass
class Canvas:
    customer_segments: str
    value_propositions: str
    channels: str
    customer_relationships: str
    revenue_streams: str
    key_resources: str
    key_activities: str
    key_partnerships: str
    cost_structure: str
```

### EmpathyMap (6 cuadrantes)
```python
@dataclass
class EmpathyMap:
    think_feel: str
    see: str
    hear: str
    say_do: str
    pains: str
    gains: str
```

### CustomerJourneyMap
```python
@dataclass
class CustomerJourneyMap:
    stages: list[CJMStage]

@dataclass
class CJMStage:
    name: str
    touchpoints: list[str]
    emotions: str
    opportunities: str
```

### ValueProposition
```python
@dataclass
class ValueProposition:
    customer_jobs: list[str]
    pains: list[str]
    gains: list[str]
    products_services: list[str]
    pain_relievers: list[str]
    gain_creators: list[str]
```

## StateManager Signals (PySide6)

| Signal | Parámetros | Descripción |
|---|---|---|
| `canvas_updated` | `Canvas` | Canvas completo regenerado |
| `field_updated` | `str, str` | (nombre_campo, nuevo_valor) |
| `empathy_updated` | `EmpathyMap` | Mapa de empatía regenerado |
| `cjm_updated` | `CustomerJourneyMap` | CJM regenerado |
| `value_prop_updated` | `ValueProposition` | Propuesta de valor regenerada |
| `generation_started` | — | Inicia animación de carga |
| `generation_finished` | — | Detiene animación de carga |
| `error_occurred` | `str` | Mensaje de error al usuario |
