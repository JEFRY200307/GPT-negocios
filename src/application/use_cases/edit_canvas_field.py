"""Caso de Uso: Edición selectiva de un campo del Canvas."""
import logging
from src.domain.entities.canvas import Canvas
from src.domain.interfaces.i_llm_strategy import ILLMStrategy
from src.domain.interfaces.i_rag_repository import IRAGRepository
from src.application.templates import FIELD_EDIT_PROMPT

logger = logging.getLogger(__name__)


class EditCanvasField:
    """
    Caso de uso: Edita un campo específico del Canvas según la instrucción
    del usuario, manteniendo la coherencia con el resto del modelo.
    """

    def __init__(self, llm: ILLMStrategy, rag: IRAGRepository):
        self._llm = llm
        self._rag = rag

    def execute(self, canvas: Canvas, field_name: str, user_instruction: str) -> str:
        """
        Mejora un campo específico del canvas.

        Args:
            canvas: Canvas completo actual (contexto de coherencia).
            field_name: Nombre del campo a mejorar (ej: 'value_propositions').
            user_instruction: Instrucción del usuario sobre cómo mejorarlo.

        Returns:
            Texto mejorado para el campo especificado.

        Raises:
            ValueError: Si el campo no existe en el Canvas.
        """
        if field_name not in Canvas.FIELD_LABELS:
            raise ValueError(f"Campo '{field_name}' no es un campo válido del Canvas.")

        current_value = getattr(canvas, field_name)
        field_label = Canvas.FIELD_LABELS[field_name]

        # Contexto RAG focalizado en el campo específico
        query = f"{field_label}: {user_instruction}"
        context_chunks = self._rag.query(query, n_results=3)
        context = "\n\n".join(context_chunks) if context_chunks else ""

        # Contexto del canvas completo para coherencia
        canvas_context = "\n".join(
            f"- {Canvas.FIELD_LABELS[k]}: {v}"
            for k, v in canvas.to_dict().items()
            if v and k != field_name
        )

        prompt = FIELD_EDIT_PROMPT.format(
            context=context,
            canvas_context=canvas_context,
            field_label=field_label,
            current_value=current_value,
            user_instruction=user_instruction,
        )

        logger.info("Editando campo '%s' con instrucción: %s", field_name, user_instruction[:50])
        return self._llm.generate(prompt, context).strip()
