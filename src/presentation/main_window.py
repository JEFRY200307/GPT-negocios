"""
MainWindow v3.0 — Interfaz conversacional tipo ChatGPT.
Layout: Header | Tabs (Chat, Canvas, Empatía, Persona, VP) | Log Panel
"""
import logging
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QTabWidget, QFrame, QPushButton, QSizePolicy,
)
from PySide6.QtCore import Qt, Slot, QTimer

from src.presentation.state_manager import StateManager
from src.presentation.widgets.chat_widget import ChatWidget
from src.presentation.widgets.canvas_widget import CanvasWidget
from src.presentation.widgets.empathy_widget import EmpathyWidget
from src.presentation.widgets.cjm_widget import CustomerMapWidget
from src.presentation.widgets.value_prop_widget import ValuePropositionWidget

logger = logging.getLogger(__name__)

TAB_INDEXES = {
    "chat": 0,
    "canvas": 1,
    "empathy": 2,
    "customer_map": 3,
    "value_prop": 4,
}


class MainWindow(QMainWindow):
    def __init__(self, state_manager: StateManager, parent=None):
        super().__init__(parent)
        self._state = state_manager
        self._is_ai_responding = False
        self.setWindowTitle("Osterwalder AI Engine v2.0")
        self.setMinimumSize(1200, 760)
        self.resize(1400, 900)
        self._build_ui()
        self._connect_signals()

    # ── Construcción de UI ─────────────────────────────────────────

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_header())
        root.addWidget(self._build_tabs(), stretch=1)
        root.addWidget(self._build_log_panel())

    def _build_header(self) -> QFrame:
        header = QFrame()
        header.setFixedHeight(52)
        header.setObjectName("header_bar")
        header.setStyleSheet("""
            QFrame#header_bar {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0a0a1f, stop:0.5 #0d0d2b, stop:1 #0a0a1f);
                border-bottom: 1px solid #1e1e4a;
            }
        """)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(12)

        # Logo
        logo_icon = QLabel("🔵")
        logo_icon.setStyleSheet("font-size: 22px;")
        logo_text = QLabel("Osterwalder AI Engine")
        logo_text.setStyleSheet(
            "font-size: 18px; font-weight: 800; color: #ffffff; letter-spacing: 0.5px;"
        )
        version = QLabel("v2.0 · Powered by Qwen3 8B")
        version.setStyleSheet("font-size: 11px; color: #666688; margin-left: 4px;")

        layout.addWidget(logo_icon)
        layout.addWidget(logo_text)
        layout.addWidget(version)
        layout.addStretch()

        # Status LLM
        self._status_dot = QLabel("●")
        self._status_dot.setStyleSheet("font-size: 14px; color: #f59e0b;")
        self._status_label = QLabel("Conectando...")
        self._status_label.setStyleSheet("font-size: 12px; color: #888899;")
        layout.addWidget(self._status_dot)
        layout.addWidget(self._status_label)

        return header

    def _build_tabs(self) -> QTabWidget:
        self._tabs = QTabWidget()
        self._tabs.setObjectName("main_tabs")
        self._tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background: #0d0d1f;
            }
            QTabBar::tab {
                background: transparent;
                color: #666688;
                padding: 10px 20px;
                font-size: 13px;
                font-weight: 600;
                border-bottom: 2px solid transparent;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                color: #ffffff;
                border-bottom: 2px solid #6c63ff;
            }
            QTabBar::tab:hover:!selected {
                color: #aaaacc;
                background: #ffffff08;
            }
        """)

        # ── Chat (Tab 0) ────────────────────────────────────────────
        self._chat_widget = ChatWidget()
        self._tabs.addTab(self._chat_widget, "💬  Asistente")

        # ── Business Model Canvas (Tab 1) ───────────────────────────
        self._canvas_widget = CanvasWidget(state_manager=self._state)
        self._tabs.addTab(self._canvas_widget, "📊  Canvas")

        # ── Mapa de Empatía (Tab 2) ─────────────────────────────────
        self._empathy_widget = EmpathyWidget(state_manager=self._state)
        self._tabs.addTab(self._empathy_widget, "❤️  Empatía")

        # ── Mapa del Cliente / Persona (Tab 3) ──────────────────────
        self._cjm_widget = CustomerMapWidget(state_manager=self._state)
        self._tabs.addTab(self._cjm_widget, "👤  Persona")

        # ── Propuesta de Valor (Tab 4) ──────────────────────────────
        self._vp_widget = ValuePropositionWidget(state_manager=self._state)
        self._tabs.addTab(self._vp_widget, "💎  Propuesta de Valor")

        self._tabs.setCurrentIndex(0)
        return self._tabs

    def _build_log_panel(self) -> QFrame:
        container = QFrame()
        container.setStyleSheet("""
            QFrame { background: #080818; border-top: 1px solid #1e1e4a; }
        """)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header del panel
        header = QFrame()
        header.setFixedHeight(28)
        header.setStyleSheet("background: #0d0d2b;")
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(12, 0, 8, 0)

        icon = QLabel("💻")
        icon.setStyleSheet("font-size: 12px;")
        title = QLabel("Consola de Actividad")
        title.setStyleSheet("font-size: 11px; font-weight: 700; color: #6c63ff; letter-spacing: 1px;")

        self._toggle_log_btn = QPushButton("▼")
        self._toggle_log_btn.setFixedSize(22, 22)
        self._toggle_log_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #666688; font-size: 12px; }
            QPushButton:hover { color: #aaaacc; }
        """)

        h_layout.addWidget(icon)
        h_layout.addWidget(title)
        h_layout.addStretch()
        h_layout.addWidget(self._toggle_log_btn)
        layout.addWidget(header)

        # Área de texto de logs
        from PySide6.QtWidgets import QPlainTextEdit
        self._log_text = QPlainTextEdit()
        self._log_text.setReadOnly(True)
        self._log_text.setMaximumBlockCount(500)
        self._log_text.setFixedHeight(100)
        self._log_text.setStyleSheet("""
            QPlainTextEdit {
                background: #080818;
                color: #6c9a8b;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
                border: none;
                padding: 4px 12px;
            }
        """)
        layout.addWidget(self._log_text)

        self._log_visible = True
        self._log_text.setVisible(True)
        self._toggle_log_btn.clicked.connect(self._toggle_log)
        return container

    # ── Conexión de señales ────────────────────────────────────────

    def _connect_signals(self) -> None:
        sm = self._state

        # LLM status
        sm.llm_status_changed.connect(self._on_llm_status)

        # Logs
        sm.log_message.connect(self._on_log_message)

        # Generación
        sm.generation_started.connect(self._on_generation_started)
        sm.generation_finished.connect(self._on_generation_finished)
        sm.generation_progress.connect(self._on_generation_progress)
        sm.tool_generation_finished.connect(self._on_tool_generation_finished)
        sm.error_occurred.connect(self._on_error)

        # Chat
        sm.chat_token.connect(self._on_chat_token)
        sm.chat_response_ready.connect(self._on_chat_done)
        sm.tool_triggered.connect(self._on_tool_triggered)

        # Widget de chat
        self._chat_widget.message_sent.connect(self._on_chat_message_sent)
        self._chat_widget.tool_button_clicked.connect(self._on_tool_button_clicked)

    # ── Slots ──────────────────────────────────────────────────────

    @Slot(bool, str)
    def _on_llm_status(self, available: bool, model_name: str) -> None:
        if available:
            self._status_dot.setStyleSheet("font-size: 14px; color: #4ade80;")
            self._status_label.setText(f"● {model_name}")
            self._status_label.setStyleSheet("font-size: 12px; color: #4ade80;")
            # Mensaje de bienvenida del asistente
            QTimer.singleShot(300, self._send_welcome_message)
        else:
            self._status_dot.setStyleSheet("font-size: 14px; color: #f87171;")
            self._status_label.setText("Sin conexión")
            self._status_label.setStyleSheet("font-size: 12px; color: #f87171;")

    def _send_welcome_message(self) -> None:
        pass  # La bienvenida la maneja el WelcomeScreen del ChatWidget

    @Slot(str)
    def _on_chat_message_sent(self, text: str) -> None:
        if not self._is_ai_responding:
            self._is_ai_responding = True
            self._chat_widget.start_ai_message()
            self._state.send_chat_message(text)

    @Slot(str)
    def _on_chat_token(self, token: str) -> None:
        self._chat_widget.start_ai_stream()
        self._chat_widget.append_ai_token(token)

    @Slot(str, list)
    def _on_chat_done(self, clean_text: str, suggestions: list) -> None:
        self._is_ai_responding = False
        self._chat_widget.finish_ai_message(clean_text, suggestions)

    @Slot(str, str)
    def _on_tool_triggered(self, tool: str, business_idea: str) -> None:
        tool_map = {
            "canvas":       ("📊 Generando Business Model Canvas...", 1),
            "empathy":      ("❤️ Generando Mapa de Empatía...",         2),
            "customer_map": ("👤 Generando Mapa del Cliente...",         3),
            "value_prop":   ("💎 Generando Propuesta de Valor...",        4),
        }
        if tool not in tool_map:
            return
        msg, tab_idx = tool_map[tool]
        logger.info("🔧 Disparando herramienta: %s | idea: %s", tool, business_idea[:50])
        # Mostrar tarjeta de progreso en el chat
        self._chat_widget.show_tool_generation("canvas")  # siempre empieza con canvas
        self._tabs.setCurrentIndex(tab_idx)
        self._state.request_canvas_generation(business_idea)

    # Mensajes de seguimiento por herramienta
    TOOL_FOLLOWUPS = {
        "canvas": (
            "✅ ¡Business Model Canvas listo! Los 9 bloques de tu modelo están en la pestaña 📊.\n\n"
            "El siguiente paso recomendado es el Mapa de Empatía para entender cómo piensa y siente tu cliente ideal.",
            ["Sí, genera el Mapa de Empatía", "¿Cómo puedo mejorar mi Canvas?", "¿Cuáles son mis clientes más importantes?"]
        ),
        "empathy": (
            "✅ ¡Mapa de Empatía listo! Ahora conoces las emociones y el entorno de tu cliente ideal.\n\n"
            "Te recomiendo continuar con el Mapa del Cliente para definir su perfil completo.",
            ["Sí, crea el Mapa del Cliente", "¿Qué descubrimos en el Mapa de Empatía?", "¿Cómo aplicar esto en mi estrategia?"]
        ),
        "customer_map": (
            "✅ ¡Mapa del Cliente listo! Ya tienes el arquetipo de cliente completo.\n\n"
            "Ahora podemos construir la Propuesta de Valor que conecta perfectamente con sus necesidades.",
            ["Sí, genera la Propuesta de Valor", "¿Cómo mejorar el perfil del cliente?", "¿Qué necesidades son prioritarias?"]
        ),
        "value_prop": (
            "🎉 ¡Análisis completo! Has construido las 4 herramientas:\n"
            "📊 Canvas · ❤️ Empatía · 👤 Persona · 💎 Propuesta de Valor\n\n"
            "¿Quieres profundizar en alguna herramienta o mejorar un aspecto específico?",
            ["Mejorar el Business Model Canvas", "Ajustar la Propuesta de Valor", "¿Cuáles son los próximos pasos?"]
        ),
    }

    @Slot(str, int, int, str)
    def _on_generation_progress(self, tool: str, current: int, total: int, label: str) -> None:
        self._chat_widget.update_tool_progress(current, total, label)

    @Slot(str)
    def _on_tool_generation_finished(self, tool: str) -> None:
        """Se llama cuando cada herramienta individual termina."""
        self._chat_widget.complete_tool_generation()
        if tool in self.TOOL_FOLLOWUPS:
            message, suggestions = self.TOOL_FOLLOWUPS[tool]
            # Si no es la última herramienta, mostrar tarjeta de la siguiente
            next_tool_map = {
                "canvas": "empathy",
                "empathy": "customer_map",
                "customer_map": "value_prop",
            }
            if tool != "value_prop":
                next_tool = next_tool_map[tool]
                self._chat_widget.show_tool_generation(next_tool)
            # Mensaje de seguimiento después de un pequeño delay
            from PySide6.QtCore import QTimer
            QTimer.singleShot(600, lambda: self._chat_widget.add_ai_followup(message, suggestions))

    @Slot(str)
    def _on_tool_button_clicked(self, tool: str) -> None:
        """Botón rápido de herramienta en barra de input del chat."""
        tool_phrases = {
            "canvas":       "Quiero que generes el Business Model Canvas completo para mi negocio",
            "empathy":      "Genera el Mapa de Empatía para mi segmento de clientes",
            "customer_map": "Crea el Mapa del Cliente / Persona Map para mi negocio",
            "value_prop":   "Construye la Propuesta de Valor para mi negocio",
        }
        if tool in tool_phrases:
            self._chat_widget.send_quick_message(tool_phrases[tool])

    @Slot(str)
    def _on_generation_started(self, message: str) -> None:
        self._status_label.setText(message)

    @Slot()
    def _on_generation_finished(self) -> None:
        model = self._state.canvas.customer_segments[:30] if self._state.canvas.customer_segments else "listo"
        self._status_label.setText(f"✅ Generación completada")
        self._status_label.setStyleSheet("font-size: 12px; color: #4ade80;")

    @Slot(str)
    def _on_error(self, error_msg: str) -> None:
        self._status_label.setText(f"❌ Error: {error_msg[:50]}")
        self._status_label.setStyleSheet("font-size: 12px; color: #f87171;")
        logger.error("Error en UI: %s", error_msg)

    @Slot(str)
    def _on_log_message(self, message: str) -> None:
        self._log_text.appendPlainText(message)

    def _toggle_log(self) -> None:
        self._log_visible = not self._log_visible
        self._log_text.setVisible(self._log_visible)
        self._toggle_log_btn.setText("▼" if self._log_visible else "▲")
