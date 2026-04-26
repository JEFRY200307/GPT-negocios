"""Interfaz para exportadores de documentos."""
from abc import ABC, abstractmethod
from src.domain.entities.canvas import Canvas
from src.domain.entities.empathy_map import EmpathyMap
from src.domain.entities.value_proposition import ValueProposition


class IDocumentExporter(ABC):
    """Contrato para exportar el contenido generado a diferentes formatos."""

    @abstractmethod
    def export_canvas(self, canvas: Canvas, filepath: str) -> None:
        """Exporta el Business Model Canvas a un archivo."""
        pass

    @abstractmethod
    def export_full_report(
        self,
        canvas: Canvas,
        empathy_map: EmpathyMap,
        value_proposition: ValueProposition,
        filepath: str,
    ) -> None:
        """Exporta el reporte completo de factibilidad."""
        pass
