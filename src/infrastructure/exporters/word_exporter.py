"""Exportador de documentos Word (.docx) con python-docx."""
import logging
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

from src.domain.entities.canvas import Canvas
from src.domain.entities.empathy_map import EmpathyMap
from src.domain.entities.value_proposition import ValueProposition
from src.domain.interfaces.i_document_exporter import IDocumentExporter

logger = logging.getLogger(__name__)


class WordExporter(IDocumentExporter):
    """Genera documentos Word con el análisis del modelo de negocio."""

    BRAND_COLOR = RGBColor(108, 99, 255)   # Púrpura principal
    ACCENT_COLOR = RGBColor(0, 212, 255)   # Cian

    def export_canvas(self, canvas: Canvas, filepath: str) -> None:
        """Exporta el Business Model Canvas a un archivo .docx."""
        doc = Document()
        self._setup_doc_style(doc)

        doc.add_heading("Business Model Canvas", level=0)
        doc.add_paragraph("Generado por Osterwalder AI Engine v2.0 · UNIVIRTUAL")

        doc.add_paragraph()
        for field_name, label in Canvas.FIELD_LABELS.items():
            content = getattr(canvas, field_name, "")
            h = doc.add_heading(label, level=2)
            h.runs[0].font.color.rgb = self.BRAND_COLOR
            p = doc.add_paragraph(content or "No generado.")
            p.paragraph_format.space_after = Pt(12)

        doc.save(filepath)
        logger.info("Canvas exportado a: %s", filepath)

    def export_full_report(
        self,
        canvas: Canvas,
        empathy_map: EmpathyMap,
        value_proposition: ValueProposition,
        filepath: str,
    ) -> None:
        """Exporta el reporte completo de factibilidad."""
        doc = Document()
        self._setup_doc_style(doc)

        doc.add_heading("Informe Comparativo de Factibilidad", level=0)
        doc.add_paragraph("Osterwalder AI Engine v2.0 · UNIVIRTUAL · Análisis de Modelo de Negocio")
        doc.add_paragraph()

        # Sección 1: Business Model Canvas
        doc.add_heading("1. Business Model Canvas", level=1)
        for field_name, label in Canvas.FIELD_LABELS.items():
            content = getattr(canvas, field_name, "")
            h = doc.add_heading(label, level=2)
            if h.runs:
                h.runs[0].font.color.rgb = self.BRAND_COLOR
            doc.add_paragraph(content or "No generado.")

        doc.add_page_break()

        # Sección 2: Mapa de Empatía
        doc.add_heading("2. Mapa de Empatía", level=1)
        for field_name, label in EmpathyMap.FIELD_LABELS.items():
            content = getattr(empathy_map, field_name, "")
            h = doc.add_heading(label, level=2)
            if h.runs:
                h.runs[0].font.color.rgb = self.ACCENT_COLOR
            doc.add_paragraph(content or "No generado.")

        doc.add_page_break()

        # Sección 3: Propuesta de Valor
        doc.add_heading("3. Propuesta de Valor", level=1)
        sections = [
            ("Trabajos del Cliente", value_proposition.customer_jobs),
            ("Dolores del Cliente", value_proposition.pains),
            ("Ganancias del Cliente", value_proposition.gains),
            ("Productos y Servicios", value_proposition.products_services),
            ("Aliviadores de Dolores", value_proposition.pain_relievers),
            ("Creadores de Ganancias", value_proposition.gain_creators),
        ]
        for label, items in sections:
            h = doc.add_heading(label, level=2)
            if h.runs:
                h.runs[0].font.color.rgb = self.BRAND_COLOR
            if items:
                for item in items:
                    doc.add_paragraph(item, style="List Bullet")
            else:
                doc.add_paragraph("No generado.")

        doc.save(filepath)
        logger.info("Reporte completo exportado a: %s", filepath)

    def _setup_doc_style(self, doc: Document) -> None:
        """Configura el estilo base del documento."""
        style = doc.styles["Normal"]
        style.font.name = "Calibri"
        style.font.size = Pt(11)
