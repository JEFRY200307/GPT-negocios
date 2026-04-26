"""Caso de Uso: Generar Mapa del Cliente (Persona Map) con token streaming."""
import logging
from typing import Callable
from src.domain.entities.canvas import Canvas
from src.domain.entities.empathy_map import EmpathyMap
from src.domain.entities.customer_journey import CustomerMap
from src.domain.interfaces.i_llm_strategy import ILLMStrategy
from src.domain.interfaces.i_rag_repository import IRAGRepository

logger = logging.getLogger(__name__)

CJM_FIELD_ORDER = [
    "persona_name",
    "persona_description",
    "demographic_characteristics",
    "customer_jobs_demo",
    "frustrations_demo",
    "joys_demo",
    "moment_scenario",
    "customer_jobs_needs",
    "joys_needs",
    "frustrations_needs",
]

CJM_FIELD_LABELS = {
    "persona_name":                 "Nombre del arquetipo de cliente (ej: 'María, la estudiante emprendedora')",
    "persona_description":          "Descripción del arquetipo en 1-2 líneas (¿nuestro usuario es el típico...?)",
    "demographic_characteristics":  "Características demográficas: edad, profesión, ingresos, familia, nivel cultural, red de apoyo",
    "customer_jobs_demo":           "Trabajo del Cliente (contexto demográfico): ¿qué tarea u objetivo intenta lograr en su vida diaria?",
    "frustrations_demo":            "Frustraciones (contexto demográfico): obstáculos y problemas en su entorno diario",
    "joys_demo":                    "Alegrías (contexto demográfico): satisfacciones y alegrías en su vida cotidiana",
    "moment_scenario":              "Momento / Escenario: ¿en qué situación específica lo situamos?",
    "customer_jobs_needs":          "Trabajo del Cliente (necesidades): ¿qué necesita lograr en ese momento/escenario?",
    "joys_needs":                   "Alegrías (necesidades): ¿qué resultados y beneficios desea obtener en ese momento?",
    "frustrations_needs":           "Frustraciones (necesidades): ¿qué le impide satisfacer sus necesidades en ese momento?",
}

CJM_FIELD_PROMPT = """Eres experto en Design Thinking y construcción de Personas (Thinkers Co.).
Estás generando el Mapa del Cliente para esta idea de negocio.

CONTEXTO:
{context}

IDEA DE NEGOCIO: {business_idea}
SEGMENTO DE CLIENTES: {customer_segment}

CAMPO A GENERAR: {field_label}

Instrucciones:
- Sé específico y concreto para este segmento.
- Responde SOLO con el contenido del campo, sin títulos ni JSON.
- Máximo 3-4 líneas. /no_think"""


class GenerateCustomerMap:
    def __init__(self, llm: ILLMStrategy, rag: IRAGRepository):
        self._llm = llm
        self._rag = rag

    def execute(
        self,
        canvas: Canvas,
        empathy_map: EmpathyMap,
        on_field: Callable[[str, str], None] | None = None,
        on_token: Callable[[str, str], None] | None = None,
        on_field_start: Callable[[str], None] | None = None,
    ) -> CustomerMap:
        query = f"perfil cliente persona {canvas.customer_segments}"
        ctx_chunks = self._rag.query(query, n_results=4)
        context = "\n\n".join(ctx_chunks) if ctx_chunks else ""
        logger.info("📚 RAG: %d fragmentos recuperados para Mapa del Cliente", len(ctx_chunks))

        accumulated: dict[str, str] = {}

        for field_name in CJM_FIELD_ORDER:
            label = CJM_FIELD_LABELS[field_name]
            logger.info("✍️  Generando Persona: %s...", label[:50])

            if on_field_start:
                on_field_start(field_name)

            prompt = CJM_FIELD_PROMPT.format(
                context=context,
                business_idea=canvas.value_propositions[:300],
                customer_segment=canvas.customer_segments[:300],
                field_label=label,
            )

            field_text = ""
            try:
                for token in self._llm.stream(prompt, ""):
                    field_text += token
                    if on_token:
                        on_token(field_name, token)

                field_text = field_text.strip()
                accumulated[field_name] = field_text
                logger.info("✅ Persona - %s completado", label[:30])

                if on_field:
                    on_field(field_name, field_text)

            except Exception as e:
                logger.error("❌ Error generando Persona '%s': %s", field_name, e)
                accumulated[field_name] = ""

        return CustomerMap.from_dict(accumulated)
