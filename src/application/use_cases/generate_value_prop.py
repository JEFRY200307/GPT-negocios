"""Caso de Uso: Generar Propuesta de Valor con token streaming."""
import logging
from typing import Callable
from src.domain.entities.canvas import Canvas
from src.domain.entities.empathy_map import EmpathyMap
from src.domain.entities.value_proposition import ValueProposition
from src.domain.interfaces.i_llm_strategy import ILLMStrategy
from src.domain.interfaces.i_rag_repository import IRAGRepository

logger = logging.getLogger(__name__)

VP_FIELD_ORDER = [
    "customer_jobs",
    "pains",
    "gains",
    "products_services",
    "pain_relievers",
    "gain_creators",
]

VP_FIELD_LABELS = {
    "customer_jobs":      "Tareas del Cliente: ¿qué trabajo funcional, social o emocional intenta realizar?",
    "pains":              "Frustraciones del Cliente: miedos, obstáculos, riesgos y malos resultados que quiere evitar",
    "gains":              "Alegrías del Cliente: resultados y beneficios que desea obtener (necesarios, esperados, deseados o inesperados)",
    "products_services":  "Productos y Servicios: lista de productos/servicios que ofrecemos para satisfacer las tareas del cliente",
    "pain_relievers":     "Aliviadores de Frustraciones: cómo nuestros productos alivian los dolores específicos del cliente",
    "gain_creators":      "Creadores de Alegrías: cómo nuestros productos crean los beneficios que el cliente espera o desea",
}

VP_FIELD_PROMPT = """Eres experto en el Value Proposition Canvas de Osterwalder & Pigneur.
Estás generando la sección indicada del lienzo de propuesta de valor.

CONTEXTO:
{context}

IDEA DE NEGOCIO: {business_idea}
SEGMENTO DE CLIENTES: {customer_segment}

SECCIÓN A GENERAR: {field_label}

Instrucciones:
- Lista 3-5 ítems concretos, cada uno en una línea separada.
- Usa lenguaje directo y específico para este negocio.
- Responde SOLO con los ítems, sin numeración, sin JSON, sin títulos. /no_think"""


class GenerateValueProposition:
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
    ) -> ValueProposition:
        query = f"propuesta de valor {canvas.value_propositions}"
        ctx_chunks = self._rag.query(query, n_results=4)
        context = "\n\n".join(ctx_chunks) if ctx_chunks else ""
        logger.info("📚 RAG: %d fragmentos recuperados para Propuesta de Valor", len(ctx_chunks))

        accumulated: dict[str, list[str]] = {}

        for field_name in VP_FIELD_ORDER:
            label = VP_FIELD_LABELS[field_name]
            logger.info("✍️  Generando VP: %s...", label[:50])

            if on_field_start:
                on_field_start(field_name)

            prompt = VP_FIELD_PROMPT.format(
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
                # Convertir texto a lista
                items = [line.strip().lstrip("•-–·").strip()
                         for line in field_text.split("\n") if line.strip()]
                accumulated[field_name] = items
                logger.info("✅ VP - %s completado (%d ítems)", label[:30], len(items))

                if on_field:
                    on_field(field_name, field_text)

            except Exception as e:
                logger.error("❌ Error generando VP '%s': %s", field_name, e)
                accumulated[field_name] = []

        return ValueProposition.from_dict(accumulated)
