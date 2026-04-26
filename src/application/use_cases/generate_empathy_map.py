"""Caso de Uso: Generar Mapa de Empatía campo a campo con token streaming."""
import logging
from typing import Callable
from src.domain.entities.canvas import Canvas
from src.domain.entities.empathy_map import EmpathyMap
from src.domain.interfaces.i_llm_strategy import ILLMStrategy
from src.domain.interfaces.i_rag_repository import IRAGRepository

logger = logging.getLogger(__name__)

EMPATHY_FIELD_ORDER = ["think_feel", "see", "hear", "say_do", "pains", "gains"]

EMPATHY_FIELD_LABELS = {
    "think_feel": "¿Qué PIENSA Y SIENTE el cliente?  (lo que realmente importa, principales preocupaciones, inquietudes y aspiraciones)",
    "see":        "¿Qué VE el cliente en su entorno? (entorno visual, amigos, oferta del mercado, estímulos cotidianos)",
    "hear":       "¿Qué ESCUCHA el cliente?  (amigos, jefe, personas influyentes, canales que lo informan)",
    "say_do":     "¿Qué DICE y HACE el cliente?  (actitud en público, aspecto, comportamiento visible hacia los demás)",
    "pains":      "¿Cuáles son sus ESFUERZOS?  (miedos, frustraciones, obstáculos, riesgos que percibe)",
    "gains":      "¿Cuáles son sus RESULTADOS deseados?  (deseos, necesidades implícitas, medida del éxito, beneficios esperados)",
}

EMPATHY_FIELD_PROMPT = """Eres experto en Design Thinking y empatía con el usuario.
Estás construyendo el Mapa de Empatía para el siguiente segmento de clientes.

CONTEXTO DE LIBROS/TESIS:
{context}

IDEA DE NEGOCIO: {business_idea}
SEGMENTO DE CLIENTES: {customer_segment}

SECCIÓN A GENERAR: {field_label}

Instrucciones:
- Escribe 2-4 ideas concretas y específicas para esta sección.
- Usa lenguaje directo, empático, orientado al cliente real.
- Responde SOLO con el contenido de la sección, sin títulos ni JSON. /no_think"""


class GenerateEmpathyMap:
    def __init__(self, llm: ILLMStrategy, rag: IRAGRepository):
        self._llm = llm
        self._rag = rag

    def execute(
        self,
        canvas: Canvas,
        on_field: Callable[[str, str], None] | None = None,
        on_token: Callable[[str, str], None] | None = None,
        on_field_start: Callable[[str], None] | None = None,
    ) -> EmpathyMap:
        query = f"empatía cliente {canvas.customer_segments}"
        ctx_chunks = self._rag.query(query, n_results=4)
        context = "\n\n".join(ctx_chunks) if ctx_chunks else ""
        logger.info("📚 RAG: %d fragmentos recuperados para Mapa de Empatía", len(ctx_chunks))

        accumulated: dict[str, str] = {}

        for field_name in EMPATHY_FIELD_ORDER:
            label = EMPATHY_FIELD_LABELS[field_name]
            logger.info("✍️  Generando empatía: %s...", label[:50])

            if on_field_start:
                on_field_start(field_name)

            prompt = EMPATHY_FIELD_PROMPT.format(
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
                logger.info("✅ Empatía - %s completado (%d chars)", label[:30], len(field_text))

                if on_field:
                    on_field(field_name, field_text)

            except Exception as e:
                logger.error("❌ Error generando empatía '%s': %s", field_name, e)
                accumulated[field_name] = ""

        return EmpathyMap.from_dict(accumulated)
