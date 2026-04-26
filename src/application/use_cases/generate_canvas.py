"""
Caso de Uso: Generar Business Model Canvas con dos modos:
1. execute_typewriter(): 9 llamadas independientes con token streaming (efecto typing)
2. execute(): Modo JSON completo como fallback
"""
import logging
from typing import Callable

from src.domain.entities.canvas import Canvas
from src.domain.interfaces.i_llm_strategy import ILLMStrategy
from src.domain.interfaces.i_rag_repository import IRAGRepository
from src.application.templates import CANVAS_FIELD_PROMPT

logger = logging.getLogger(__name__)

# Orden de generación (metodología Osterwalder)
CANVAS_FIELD_ORDER = [
    "customer_segments",
    "value_propositions",
    "channels",
    "customer_relationships",
    "revenue_streams",
    "key_resources",
    "key_activities",
    "key_partnerships",
    "cost_structure",
]


class GenerateCanvas:
    def __init__(self, llm: ILLMStrategy, rag: IRAGRepository):
        self._llm = llm
        self._rag = rag

    def execute(
        self,
        business_idea: str,
        on_field: Callable[[str, str], None] | None = None,
        on_token: Callable[[str, str], None] | None = None,
        on_field_start: Callable[[str], None] | None = None,
    ) -> Canvas:
        """
        Genera el Canvas completo campo a campo con efecto typewriter.

        Args:
            business_idea: Descripción de la idea de negocio.
            on_field: Callback cuando un campo COMPLETA: (field_name, full_value)
            on_token: Callback por cada TOKEN: (field_name, token_chunk) → efecto typewriter
            on_field_start: Callback cuando INICIA un campo: (field_name)
        """
        rag_ctx = self._rag.query(business_idea, n_results=4)
        context = "\n\n".join(rag_ctx) if rag_ctx else ""
        logger.info("📚 RAG: %d fragmentos recuperados para el Canvas", len(rag_ctx))

        accumulated_fields: dict[str, str] = {}

        for field_name in CANVAS_FIELD_ORDER:
            label = Canvas.FIELD_LABELS[field_name]
            logger.info("✍️  Generando: %s...", label)

            if on_field_start:
                on_field_start(field_name)

            prompt = CANVAS_FIELD_PROMPT.format(
                context=context,
                business_idea=business_idea,
                field_label=label,
            )

            field_text = ""
            try:
                for token in self._llm.stream(prompt, ""):
                    field_text += token
                    if on_token:
                        on_token(field_name, token)

                # Limpiar posibles artefactos del modelo
                field_text = field_text.strip()

                accumulated_fields[field_name] = field_text
                logger.info("✅ Completado: %s (%d caracteres)", label, len(field_text))

                if on_field:
                    on_field(field_name, field_text)

            except Exception as e:
                logger.error("❌ Error generando '%s': %s", label, e)
                accumulated_fields[field_name] = f"Error al generar: {e}"

        return Canvas.from_dict(accumulated_fields)
