"""Entidad del dominio: Mapa del Cliente (Persona Map - Thinkers Co.)."""
from __future__ import annotations
from dataclasses import dataclass
from typing import ClassVar


@dataclass
class CustomerMap:
    """
    Representa el Mapa del Cliente según la metodología Thinkers Co.
    Estructura: PERSONA central + lado Demográfico (izquierda) + lado Necesidades (derecha).
    """

    # ── PERSONA (centro) ──────────────────────────────────────────
    persona_name: str = ""          # Nombre del arquetipo de cliente
    persona_description: str = ""   # "¿nuestro usuario es el típico...?"

    # ── LADO IZQUIERDO: Características Demográficas / Comunidad ──
    demographic_characteristics: str = ""  # Edad, profesión, ingresos, familia, nivel cultural
    customer_jobs_demo: str = ""           # Trabajo del Cliente (contexto demográfico)
    frustrations_demo: str = ""            # Frustraciones del Cliente
    joys_demo: str = ""                    # Alegrías del Cliente
    moment_scenario: str = ""             # Momento / Escenario donde lo situamos

    # ── LADO DERECHO: Necesidades / Motivaciones ──────────────────
    customer_jobs_needs: str = ""      # Trabajo del Cliente (motivaciones)
    joys_needs: str = ""               # Alegrías del Cliente (motivaciones)
    frustrations_needs: str = ""       # Frustraciones del Cliente (motivaciones)

    def to_dict(self) -> dict:
        return {
            "persona_name": self.persona_name,
            "persona_description": self.persona_description,
            "demographic_characteristics": self.demographic_characteristics,
            "customer_jobs_demo": self.customer_jobs_demo,
            "frustrations_demo": self.frustrations_demo,
            "joys_demo": self.joys_demo,
            "moment_scenario": self.moment_scenario,
            "customer_jobs_needs": self.customer_jobs_needs,
            "joys_needs": self.joys_needs,
            "frustrations_needs": self.frustrations_needs,
        }

    @classmethod
    def from_dict(cls, data: dict) -> CustomerMap:
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    FIELD_LABELS: ClassVar[dict[str, str]] = {
        "persona_name": "Nombre de la Persona",
        "persona_description": "Perfil / Descripción",
        "demographic_characteristics": "Características Demográficas",
        "customer_jobs_demo": "Trabajo del Cliente (Demográfico)",
        "frustrations_demo": "Frustraciones del Cliente (Demográfico)",
        "joys_demo": "Alegrías del Cliente (Demográfico)",
        "moment_scenario": "Momento / Escenario",
        "customer_jobs_needs": "Trabajo del Cliente (Necesidades)",
        "joys_needs": "Alegrías del Cliente (Necesidades)",
        "frustrations_needs": "Frustraciones del Cliente (Necesidades)",
    }
