"""Entidades del dominio: Mapa de Empatía."""
from __future__ import annotations
from dataclasses import dataclass
from typing import ClassVar


@dataclass
class EmpathyMap:
    """Representa los 6 cuadrantes del Mapa de Empatía."""

    think_feel: str = ""   # ¿Qué piensa y siente?
    see: str = ""          # ¿Qué ve?
    hear: str = ""         # ¿Qué escucha?
    say_do: str = ""       # ¿Qué dice y hace?
    pains: str = ""        # Dolores / Frustraciones
    gains: str = ""        # Ganancias / Beneficios buscados

    def to_dict(self) -> dict:
        return {
            "think_feel": self.think_feel,
            "see": self.see,
            "hear": self.hear,
            "say_do": self.say_do,
            "pains": self.pains,
            "gains": self.gains,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "EmpathyMap":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    FIELD_LABELS: ClassVar[dict[str, str]] = {
        "think_feel": "¿Qué piensa y siente?",
        "see": "¿Qué ve?",
        "hear": "¿Qué escucha?",
        "say_do": "¿Qué dice y hace?",
        "pains": "Dolores",
        "gains": "Ganancias",
    }
