"""Entidades del dominio: Business Model Canvas (9 bloques de Osterwalder)."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import ClassVar


@dataclass
class Canvas:
    """Representa los 9 bloques del Business Model Canvas de Osterwalder."""

    customer_segments: str = ""
    value_propositions: str = ""
    channels: str = ""
    customer_relationships: str = ""
    revenue_streams: str = ""
    key_resources: str = ""
    key_activities: str = ""
    key_partnerships: str = ""
    cost_structure: str = ""

    def to_dict(self) -> dict:
        return {
            "customer_segments": self.customer_segments,
            "value_propositions": self.value_propositions,
            "channels": self.channels,
            "customer_relationships": self.customer_relationships,
            "revenue_streams": self.revenue_streams,
            "key_resources": self.key_resources,
            "key_activities": self.key_activities,
            "key_partnerships": self.key_partnerships,
            "cost_structure": self.cost_structure,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Canvas":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    def update_field(self, field_name: str, value: str) -> None:
        """Actualiza un campo específico del canvas."""
        if hasattr(self, field_name):
            setattr(self, field_name, value)
        else:
            raise ValueError(f"Campo '{field_name}' no existe en el Canvas.")

    @property
    def is_complete(self) -> bool:
        """Retorna True si todos los bloques tienen contenido."""
        return all(getattr(self, f.name) for f in self.__dataclass_fields__.values())

    FIELD_LABELS: ClassVar[dict[str, str]] = {
        "customer_segments": "Segmentos de Clientes",
        "value_propositions": "Propuesta de Valor",
        "channels": "Canales",
        "customer_relationships": "Relación con Clientes",
        "revenue_streams": "Fuentes de Ingreso",
        "key_resources": "Recursos Clave",
        "key_activities": "Actividades Clave",
        "key_partnerships": "Socios Clave",
        "cost_structure": "Estructura de Costos",
    }
