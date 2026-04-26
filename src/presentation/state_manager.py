"""
StateManager: Gestor de estado global reactivo para la UI PySide6.
- Corrige race condition de llm_status (QTimer.singleShot)
- Cadena automática: Canvas → Empatía → Mapa del Cliente → Propuesta de Valor
- Señal log_message para el panel de actividad
"""
import logging
from typing import Optional

from PySide6.QtCore import QObject, Signal, QRunnable, QThreadPool, QTimer, Slot

from src.domain.entities.canvas import Canvas
from src.domain.entities.empathy_map import EmpathyMap
from src.domain.entities.customer_journey import CustomerMap
from src.domain.entities.value_proposition import ValueProposition
from src.domain.interfaces.i_llm_strategy import ILLMStrategy
from src.domain.interfaces.i_rag_repository import IRAGRepository
from src.application.use_cases.generate_canvas import GenerateCanvas
from src.application.use_cases.generate_empathy_map import GenerateEmpathyMap
from src.application.use_cases.generate_customer_map import GenerateCustomerMap
from src.application.use_cases.generate_value_prop import GenerateValueProposition
from src.application.use_cases.edit_canvas_field import EditCanvasField
from src.application.use_cases.chat_assistant import ChatAssistant

logger = logging.getLogger(__name__)


class GenerationWorker(QRunnable):
    """Worker para ejecutar generación LLM en hilo secundario."""

    class Signals(QObject):
        finished = Signal(object)
        error = Signal(str)

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = self.Signals()

    @Slot()
    def run(self):
        try:
            result = self.fn(*self.args, **self.kwargs)
            self.signals.finished.emit(result)
        except Exception as e:
            logger.error("Error en worker: %s", e)
            self.signals.error.emit(str(e))


class StateManager(QObject):
    """Gestor de estado central de la aplicación."""

    # ── Señales de actualización ──────────────────────────────────
    canvas_updated = Signal(object)
    field_updated = Signal(str, str)
    canvas_token_appended = Signal(str, str)
    canvas_field_started = Signal(str)
    empathy_updated = Signal(object)
    empathy_token_appended = Signal(str, str)
    empathy_field_started = Signal(str)
    cjm_updated = Signal(object)
    cjm_token_appended = Signal(str, str)
    cjm_field_started = Signal(str)
    value_prop_updated = Signal(object)
    vp_token_appended = Signal(str, str)
    vp_field_started = Signal(str)
    # Chat signals
    chat_token = Signal(str)
    chat_response_ready = Signal(str, list)
    tool_triggered = Signal(str, str)           # (tool, business_idea)
    generation_started = Signal(str)
    generation_finished = Signal()
    generation_progress = Signal(str, int, int, str)  # (tool, current, total, field_label)
    tool_generation_finished = Signal(str)             # tool_name
    error_occurred = Signal(str)
    llm_status_changed = Signal(bool, str)
    log_message = Signal(str)

    def __init__(
        self,
        llm_strategy: ILLMStrategy,
        rag_repository: IRAGRepository,
        parent: Optional[QObject] = None,
    ):
        super().__init__(parent)
        self._llm = llm_strategy
        self._rag = rag_repository
        self._thread_pool = QThreadPool.globalInstance()

        self._canvas = Canvas()
        self._empathy_map = EmpathyMap()
        self._cjm = CustomerMap()
        self._value_proposition = ValueProposition()
        self._business_idea = ""

        # Casos de uso
        self._generate_canvas_uc = GenerateCanvas(llm=self._llm, rag=self._rag)
        self._generate_empathy_uc = GenerateEmpathyMap(llm=self._llm, rag=self._rag)
        self._generate_customer_map_uc = GenerateCustomerMap(llm=self._llm, rag=self._rag)
        self._generate_value_prop_uc = GenerateValueProposition(llm=self._llm, rag=self._rag)
        self._edit_field_uc = EditCanvasField(llm=self._llm, rag=self._rag)
        self._chat_uc = ChatAssistant(llm=self._llm, rag=self._rag)

        # ── FIX: verificar LLM DESPUÉS de que los slots estén conectados ──
        QTimer.singleShot(800, self._check_llm_status)

        # Registrar el panel de logs con Python logging
        self._setup_log_bridge()

    def _setup_log_bridge(self):
        """Conecta el sistema de logging de Python con la señal log_message."""
        manager = self

        class UILogHandler(logging.Handler):
            def emit(self, record):
                try:
                    msg = self.format(record)
                    manager.log_message.emit(msg)
                except RuntimeError:
                    pass  # QObject ya fue eliminado (al cerrar la app)
                except Exception:
                    pass

        handler = UILogHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s  %(message)s", "%H:%M:%S"))
        handler.setLevel(logging.INFO)
        logging.getLogger().addHandler(handler)

    # ── Propiedades ───────────────────────────────────────────────

    @property
    def canvas(self) -> Canvas:
        return self._canvas

    @property
    def empathy_map(self) -> EmpathyMap:
        return self._empathy_map

    @property
    def customer_journey_map(self) -> CustomerMap:
        return self._cjm

    @property
    def value_proposition(self) -> ValueProposition:
        return self._value_proposition

    @property
    def business_idea(self) -> str:
        return self._business_idea

    # ── Acciones públicas ─────────────────────────────────────────

    def send_chat_message(self, user_message: str) -> None:
        """Envía mensaje al asistente y hace stream de la respuesta en el chat."""
        self._chat_uc.set_canvas_context(self._canvas)
        logger.info("💬 Chat: '%s'", user_message[:60])

        def _chat_worker():
            tokens_buffer = []

            def on_token(token: str):
                self.chat_token.emit(token)

            clean, suggestions, tool = self._chat_uc.send_message_stream(
                user_message, on_token=on_token
            )
            return clean, suggestions, tool

        worker = GenerationWorker(_chat_worker)
        worker.signals.finished.connect(self._on_chat_done)
        worker.signals.error.connect(lambda e: self.chat_response_ready.emit(
            f"Lo siento, ocurrió un error: {e}", []
        ))
        self._thread_pool.start(worker)

    @Slot(object)
    def _on_chat_done(self, result) -> None:
        clean, suggestions, tool = result
        self.chat_response_ready.emit(clean, suggestions)
        if tool:
            business_idea = self._chat_uc.get_last_user_idea()
            logger.info("🔧 Herramienta detectada: %s | Idea: %s", tool, business_idea[:60])
            self._business_idea = business_idea  # guardar para uso posterior
            self.tool_triggered.emit(tool, business_idea)

    def request_canvas_generation(self, business_idea: str) -> None:
        """Inicia la cadena completa con typewriter streaming campo a campo."""
        self._business_idea = business_idea
        rag_count = self._rag.get_collection_count()
        logger.info("🚀 Iniciando generación para: '%s'", business_idea[:60])
        logger.info("📚 Base de conocimiento activa: %d fragmentos disponibles", rag_count)
        self.generation_started.emit("⏳ Generando Business Model Canvas...")

        def _typewriter_worker():
            counter = [0]
            FIELD_LABELS = {
                "customer_segments": "Segmentos de Clientes",
                "value_propositions": "Propuesta de Valor",
                "channels": "Canales",
                "customer_relationships": "Relación con Clientes",
                "revenue_streams": "Fuentes de Ingreso",
                "key_resources": "Recursos Clave",
                "key_activities": "Actividades Clave",
                "key_partners": "Socios Clave",
                "cost_structure": "Estructura de Costos",
            }

            def on_field_start(field_name: str):
                counter[0] += 1
                label = FIELD_LABELS.get(field_name, field_name)
                self.canvas_field_started.emit(field_name)
                self.generation_progress.emit("canvas", counter[0], 9, label)

            def on_token(field_name: str, token: str):
                self.canvas_token_appended.emit(field_name, token)

            def on_field_complete(field_name: str, value: str):
                try:
                    self._canvas.update_field(field_name, value)
                except Exception:
                    pass

            return self._generate_canvas_uc.execute(
                business_idea,
                on_field=on_field_complete,
                on_token=on_token,
                on_field_start=on_field_start,
            )

        worker = GenerationWorker(_typewriter_worker)
        worker.signals.finished.connect(self._on_canvas_generated)
        worker.signals.error.connect(self._on_generation_error)
        self._thread_pool.start(worker)

    def request_field_edit(self, field_name: str, instruction: str) -> None:
        label = Canvas.FIELD_LABELS.get(field_name, field_name)
        logger.info("✏️  Editando campo '%s'...", label)
        self.generation_started.emit(f"⏳ Mejorando '{label}'...")

        worker = GenerationWorker(self._edit_field_uc.execute, self._canvas, field_name, instruction)
        worker.signals.finished.connect(lambda r: self._on_field_edited(field_name, r))
        worker.signals.error.connect(self._on_generation_error)
        self._thread_pool.start(worker)

    def update_field_directly(self, field_name: str, value: str) -> None:
        try:
            self._canvas.update_field(field_name, value)
        except ValueError as e:
            self.error_occurred.emit(str(e))

    # ── Slots internos — cadena de generación ─────────────────────

    @Slot(object)
    def _on_canvas_generated(self, canvas: Canvas) -> None:
        self._canvas = canvas
        self.canvas_updated.emit(canvas)
        self.tool_generation_finished.emit("canvas")
        logger.info("✅ Business Model Canvas generado correctamente")
        self.generation_started.emit("⏳ Generando Mapa de Empatía...")
        logger.info("🔄 Iniciando Mapa de Empatía...")

        def _empathy_worker():
            counter = [0]
            FIELD_LABELS = {
                "think_feel": "Piensa y Siente",
                "see": "Ve",
                "hear": "Oye",
                "say_do": "Dice y Hace",
                "pains": "Esfuerzos",
                "gains": "Resultados",
            }
            def on_start(f):
                counter[0] += 1
                self.empathy_field_started.emit(f)
                self.generation_progress.emit("empathy", counter[0], 6, FIELD_LABELS.get(f, f))
            def on_token(f, t): self.empathy_token_appended.emit(f, t)
            def on_done(f, v): pass
            return self._generate_empathy_uc.execute(
                canvas, on_field=on_done, on_token=on_token, on_field_start=on_start
            )

        worker = GenerationWorker(_empathy_worker)
        worker.signals.finished.connect(self._on_empathy_generated)
        worker.signals.error.connect(self._on_generation_error)
        self._thread_pool.start(worker)

    @Slot(object)
    def _on_empathy_generated(self, empathy_map: EmpathyMap) -> None:
        self._empathy_map = empathy_map
        self.empathy_updated.emit(empathy_map)
        self.tool_generation_finished.emit("empathy")
        logger.info("✅ Mapa de Empatía generado correctamente")
        self.generation_started.emit("⏳ Generando Mapa del Cliente...")
        logger.info("🔄 Iniciando Mapa del Cliente...")

        def _cjm_worker():
            counter = [0]
            FIELD_LABELS = {
                "persona_name": "Nombre del Arquetipo",
                "persona_description": "Descripción",
                "demographic_characteristics": "Demografía",
                "customer_jobs_demo": "Trabajo del Cliente (Demo)",
                "frustrations_demo": "Frustraciones (Demo)",
                "joys_demo": "Alegrías (Demo)",
                "moment_scenario": "Momento / Escenario",
                "customer_jobs_needs": "Trabajo del Cliente (Necesidades)",
                "joys_needs": "Alegrías (Necesidades)",
                "frustrations_needs": "Frustraciones (Necesidades)",
            }
            def on_start(f):
                counter[0] += 1
                self.cjm_field_started.emit(f)
                self.generation_progress.emit("customer_map", counter[0], 10, FIELD_LABELS.get(f, f))
            def on_token(f, t): self.cjm_token_appended.emit(f, t)
            def on_done(f, v): pass
            return self._generate_customer_map_uc.execute(
                self._canvas, empathy_map,
                on_field=on_done, on_token=on_token, on_field_start=on_start
            )

        worker = GenerationWorker(_cjm_worker)
        worker.signals.finished.connect(self._on_customer_map_generated)
        worker.signals.error.connect(self._on_generation_error)
        self._thread_pool.start(worker)

    @Slot(object)
    def _on_customer_map_generated(self, customer_map: CustomerMap) -> None:
        self._cjm = customer_map
        self.cjm_updated.emit(customer_map)
        self.tool_generation_finished.emit("customer_map")
        logger.info("✅ Mapa del Cliente generado correctamente")
        self.generation_started.emit("⏳ Generando Propuesta de Valor...")
        logger.info("🔄 Iniciando Propuesta de Valor...")

        def _vp_worker():
            counter = [0]
            FIELD_LABELS = {
                "customer_jobs": "Tareas del Cliente",
                "pains": "Frustraciones",
                "gains": "Alegrías",
                "products_services": "Productos y Servicios",
                "pain_relievers": "Aliviadores",
                "gain_creators": "Creadores de Alegrías",
            }
            def on_start(f):
                counter[0] += 1
                self.vp_field_started.emit(f)
                self.generation_progress.emit("value_prop", counter[0], 6, FIELD_LABELS.get(f, f))
            def on_token(f, t): self.vp_token_appended.emit(f, t)
            def on_done(f, v): pass
            return self._generate_value_prop_uc.execute(
                self._canvas, self._empathy_map,
                on_field=on_done, on_token=on_token, on_field_start=on_start
            )

        worker = GenerationWorker(_vp_worker)
        worker.signals.finished.connect(self._on_value_prop_generated)
        worker.signals.error.connect(self._on_generation_error)
        self._thread_pool.start(worker)

    @Slot(object)
    def _on_value_prop_generated(self, vp: ValueProposition) -> None:
        self._value_proposition = vp
        self.value_prop_updated.emit(vp)
        logger.info("✅ Propuesta de Valor generada correctamente")
        logger.info("🎉 ¡Análisis completo! Las 4 herramientas están listas.")
        self.generation_finished.emit()
        # Actualizar contexto del chat con el canvas generado
        self._chat_uc.set_canvas_context(self._canvas)

    @Slot(str, str)
    def _on_field_edited(self, field_name: str, new_value: str) -> None:
        self._canvas.update_field(field_name, new_value)
        self.field_updated.emit(field_name, new_value)
        self.generation_finished.emit()

    @Slot(str)
    def _on_generation_error(self, error_msg: str) -> None:
        self.generation_finished.emit()
        self.error_occurred.emit(error_msg)
        logger.error("Error en generación: %s", error_msg)

    # ── LLM Status ────────────────────────────────────────────────

    def _check_llm_status(self) -> None:
        """Verifica disponibilidad del LLM (se llama con delay via QTimer)."""
        logger.info("🔍 Verificando conexión con el motor LLM...")
        available = self._llm.is_available()
        self.llm_status_changed.emit(available, self._llm.model_name)
        if available:
            logger.info("✅ Motor LLM conectado: %s", self._llm.model_name)
        else:
            logger.warning("⚠️  Motor LLM no disponible: %s", self._llm.model_name)
