"""Entidades del dominio: Propuesta de Valor (Value Proposition Canvas)."""
from dataclasses import dataclass, field


@dataclass
class ValueProposition:
    """
    Representa el Value Proposition Canvas de Osterwalder.
    Lado izquierdo: Propuesta de valor | Lado derecho: Perfil del cliente.
    """

    # Perfil del Cliente
    customer_jobs: list[str] = field(default_factory=list)
    pains: list[str] = field(default_factory=list)
    gains: list[str] = field(default_factory=list)

    # Propuesta de Valor
    products_services: list[str] = field(default_factory=list)
    pain_relievers: list[str] = field(default_factory=list)
    gain_creators: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "customer_jobs": self.customer_jobs,
            "pains": self.pains,
            "gains": self.gains,
            "products_services": self.products_services,
            "pain_relievers": self.pain_relievers,
            "gain_creators": self.gain_creators,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ValueProposition":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
