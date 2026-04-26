"""
Caso de Uso: ChatAssistant
Asistente conversacional de modelado de negocios con Osterwalder.
Mantiene historial, detecta intención de herramienta y extrae sugerencias.
"""
import logging
import re
from typing import Iterator, Callable

from src.domain.interfaces.i_llm_strategy import ILLMStrategy
from src.domain.interfaces.i_rag_repository import IRAGRepository
from src.domain.entities.canvas import Canvas

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Eres "Osterwalder AI", un asistente experto y amigable en modelamiento de negocios.
Tu especialidad son exactamente estas 4 herramientas:

1. 📊 **Business Model Canvas** — Los 9 bloques de Osterwalder
2. ❤️ **Mapa de Empatía** — Piensa/Siente, Ve, Oye, Dice/Hace, Esfuerzos, Resultados
3. 👤 **Mapa del Cliente** — Metodología Thinkers Co. (Persona Map)
4. 💎 **Propuesta de Valor** — Strategyzer: Perfil del Cliente + Mapa de Valor

CONTEXTO DE CONOCIMIENTO:
{context}

ESTADO ACTUAL DEL ANÁLISIS:
{canvas_state}

REGLAS ESTRICTAS DE COMPORTAMIENTO:
1. Responde SIEMPRE en el mismo idioma que el usuario.
2. Sé conciso, amigable y orientado a la acción.
3. CUANDO VAYAS A GENERAR UNA HERRAMIENTA:
   - Escribe EXACTAMENTE 1-2 frases confirmando que la generarás (NO la generes en el chat).
   - El sistema la generará automáticamente en la pestaña correspondiente.
   - Incluye el marcador al FINAL: [GENERATE:canvas] | [GENERATE:empathy] | [GENERATE:customer_map] | [GENERATE:value_prop]
   - Ejemplo correcto: "¡Perfecto! Voy a generar tu Business Model Canvas ahora mismo. [GENERATE:canvas]"
   - MAL EJEMPLO: generar los 9 bloques completos en el chat antes del marcador.
4. Si el usuario no ha dado suficiente información del negocio, pídela antes de generar.
5. Incluye SIEMPRE al final 2-3 sugerencias en formato EXACTO:
   [SUGGESTIONS]
   Pregunta 1
   Pregunta 2
   [/SUGGESTIONS]
6. No uses markdown complejo (no ```, no ###), sé conversacional."""

TOOL_TRIGGERS = {
    "[GENERATE:canvas]": "canvas",
    "[GENERATE:empathy]": "empathy",
    "[GENERATE:customer_map]": "customer_map",
    "[GENERATE:value_prop]": "value_prop",
}


class ChatAssistant:
    """Gestiona la conversación con historial y detección de herramientas."""

    def __init__(self, llm: ILLMStrategy, rag: IRAGRepository):
        self._llm = llm
        self._rag = rag
        self._history: list[dict] = []  # [{"role": ..., "content": ...}]
        self._canvas: Canvas | None = None

    def set_canvas_context(self, canvas: Canvas) -> None:
        """Actualiza el contexto del canvas para inyectarlo en el system prompt."""
        self._canvas = canvas

    def send_message_stream(
        self,
        user_message: str,
        on_token: Callable[[str], None],
    ) -> tuple[str, list[str], str | None]:
        """
        Envía un mensaje y hace stream de la respuesta.
        Returns: (full_response, suggestions, tool_trigger|None)
        """
        # Buscar contexto RAG relevante
        ctx_chunks = self._rag.query(user_message, n_results=3)
        context = "\n\n".join(ctx_chunks) if ctx_chunks else "No hay contexto disponible."

        # Construir estado actual del canvas
        canvas_state = self._build_canvas_state()

        # System prompt dinámico con contexto
        system_content = SYSTEM_PROMPT.format(
            context=context,
            canvas_state=canvas_state,
        )

        # Añadir mensaje del usuario al historial
        self._history.append({"role": "user", "content": user_message})

        # Construir lista de mensajes para el LLM
        messages = [{"role": "system", "content": system_content}] + self._history

        # Stream de respuesta
        full_response = ""
        try:
            if hasattr(self._llm, "chat_stream"):
                for token in self._llm.chat_stream(messages):
                    full_response += token
                    on_token(token)
            else:
                # Fallback: formatear historial como prompt
                history_text = "\n".join(
                    f"{'Usuario' if m['role'] == 'user' else 'Asistente'}: {m['content']}"
                    for m in self._history
                )
                prompt = f"{system_content}\n\n{history_text}\nAsistente:"
                for token in self._llm.stream(prompt, ""):
                    full_response += token
                    on_token(token)
        except Exception as e:
            logger.error("Error en chat: %s", e)
            full_response = f"Lo siento, tuve un problema al procesar tu mensaje: {e}"
            on_token(full_response)

        # Extraer sugerencias y marcador de herramienta
        clean_response, suggestions, tool = self._parse_response(full_response)

        # Guardar respuesta limpia en el historial
        self._history.append({"role": "assistant", "content": clean_response})

        # Limitar historial a 20 turnos para no sobrepasar el contexto
        if len(self._history) > 40:
            self._history = self._history[-40:]

        return clean_response, suggestions, tool

    def get_last_user_idea(self) -> str:
        """Extrae la idea de negocio más reciente del historial de conversación."""
        for msg in reversed(self._history):
            if msg["role"] == "user" and len(msg["content"]) > 15:
                return msg["content"]
        return "negocio sin especificar"

    def _parse_response(self, raw: str) -> tuple[str, list[str], str | None]:
        """Extrae sugerencias y marcador de herramienta de la respuesta cruda."""
        tool = None
        clean = raw

        # Detectar trigger de herramienta
        for marker, tool_name in TOOL_TRIGGERS.items():
            if marker in clean:
                tool = tool_name
                clean = clean.replace(marker, "").strip()
                break

        # Extraer sugerencias
        suggestions = []
        sugg_pattern = re.search(
            r'\[SUGGESTIONS\](.*?)\[/SUGGESTIONS\]', clean, re.DOTALL
        )
        if sugg_pattern:
            block = sugg_pattern.group(1).strip()
            suggestions = [
                line.strip().lstrip("•-–·").strip()
                for line in block.split("\n")
                if line.strip() and not line.strip().startswith("[")
            ]
            clean = clean[:sugg_pattern.start()].strip()

        return clean, suggestions, tool

    def _build_canvas_state(self) -> str:
        if not self._canvas or not self._canvas.is_complete:
            return "Aún no se ha generado ninguna herramienta."
        lines = []
        for field, label in Canvas.FIELD_LABELS.items():
            val = getattr(self._canvas, field, "")
            if val:
                lines.append(f"- {label}: {val[:100]}...")
        return "\n".join(lines) if lines else "Canvas parcialmente generado."
