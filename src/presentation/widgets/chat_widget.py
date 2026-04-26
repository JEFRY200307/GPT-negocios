"""
ChatWidget — Interfaz de chat conversacional estilo ChatGPT/Gemini.
Pantalla de bienvenida estática (como ChatGPT) que desaparece al primer mensaje.
"""
import logging
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QPushButton, QScrollArea, QFrame, QSizePolicy, QStackedWidget,
)
from PySide6.QtCore import Qt, Signal, Slot, QDateTime, QTimer
from PySide6.QtGui import QTextCursor

logger = logging.getLogger(__name__)


# ── Pantalla de Bienvenida ─────────────────────────────────────────────────

class _WelcomeScreen(QWidget):
    """
    Pantalla inicial estática — igual que ChatGPT/Gemini.
    Muestra nombre, descripción y sugerencias de inicio.
    Desaparece en cuanto el usuario envía el primer mensaje.
    """

    suggestion_clicked = Signal(str)

    STARTER_SUGGESTIONS = [
        ("📊", "Crea un Business Model Canvas para mi startup de tecnología educativa"),
        ("❤️", "Ayúdame a entender mejor a mis clientes con un Mapa de Empatía"),
        ("👤", "Define el perfil de mi cliente ideal para mi nuevo negocio"),
        ("💎", "¿Cómo construyo una Propuesta de Valor diferenciada?"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 0, 40, 40)
        layout.setSpacing(0)
        layout.addStretch(2)

        # ── Icono + Nombre ─────────────────────────────────────────
        icon = QLabel("🤖")
        icon.setStyleSheet("font-size: 56px;")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)

        name = QLabel("Osterwalder AI")
        name.setStyleSheet(
            "font-size: 32px; font-weight: 800; color: #ffffff; letter-spacing: -0.5px;"
        )
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)

        desc = QLabel(
            "Tu asistente experto en modelamiento de negocios.\n"
            "Te acompaño con el Business Model Canvas, Mapa de Empatía,\n"
            "Mapa del Cliente y Propuesta de Valor."
        )
        desc.setStyleSheet("font-size: 14px; color: #8888aa; line-height: 1.6;")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setWordWrap(True)

        layout.addWidget(icon)
        layout.addSpacing(12)
        layout.addWidget(name)
        layout.addSpacing(8)
        layout.addWidget(desc)
        layout.addStretch(1)

        # ── Sugerencias ────────────────────────────────────────────
        sugg_label = QLabel("¿Con qué quieres empezar?")
        sugg_label.setStyleSheet("font-size: 12px; color: #555577; font-weight: 600;")
        sugg_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(sugg_label)
        layout.addSpacing(12)

        # Grid 2×2 de sugerencias
        grid_top = QHBoxLayout()
        grid_top.setSpacing(10)
        grid_bot = QHBoxLayout()
        grid_bot.setSpacing(10)

        for i, (emoji, text) in enumerate(self.STARTER_SUGGESTIONS):
            btn = self._make_suggestion_card(emoji, text)
            if i < 2:
                grid_top.addWidget(btn)
            else:
                grid_bot.addWidget(btn)

        layout.addLayout(grid_top)
        layout.addSpacing(10)
        layout.addLayout(grid_bot)
        layout.addStretch(2)

    def _make_suggestion_card(self, emoji: str, text: str) -> QPushButton:
        btn = QPushButton()
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        btn.setFixedHeight(64)
        btn.setStyleSheet("""
            QPushButton {
                background: #111130;
                border: 1px solid #2a2a5a;
                border-radius: 12px;
                color: #ccccee;
                font-size: 12px;
                text-align: left;
                padding: 10px 14px;
            }
            QPushButton:hover {
                background: #1a1a45;
                border-color: #6c63ff;
                color: #ffffff;
            }
        """)
        btn.setText(f"{emoji}  {text}")
        btn.clicked.connect(lambda: self.suggestion_clicked.emit(text))
        return btn


# ── Tarjeta de Progreso de Herramienta ───────────────────────────────────────

class _GenerationProgressCard(QFrame):
    def __init__(self, tool: str, parent=None):
        super().__init__(parent)
        self._tool = tool
        self._wrapper = None
        self._build_ui()

    def _build_ui(self):
        self.setStyleSheet("""
            _GenerationProgressCard {
                background: #1a1a3e;
                border: 1px solid #3a3a7a;
                border-radius: 12px;
            }
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        self._icon = QLabel("⏳")
        self._icon.setStyleSheet("font-size: 16px;")
        
        self._text = QLabel("Iniciando generación...")
        self._text.setStyleSheet("color: #e8e8ff; font-size: 12px;")
        
        layout.addWidget(self._icon)
        layout.addWidget(self._text)

    def update_progress(self, current: int, field_label: str) -> None:
        self._icon.setText("⚡")
        self._text.setText(f"Generando: {field_label}...")

    def finish(self) -> None:
        self._icon.setText("✅")
        self._text.setText("Generación completada")
        self._text.setStyleSheet("color: #4ade80; font-weight: bold; font-size: 12px;")


# ── Burbuja de Mensaje ─────────────────────────────────────────────────────

class _MessageBubble(QFrame):
    def __init__(self, role: str, parent=None):
        super().__init__(parent)
        self._role = role
        self._is_user = role == "user"
        self._full_text = ""
        self._build_ui()

    def _build_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(10)

        avatar = QLabel("👤" if self._is_user else "🤖")
        avatar.setStyleSheet("font-size: 20px;")
        avatar.setFixedWidth(32)
        avatar.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        bubble = QFrame()
        if self._is_user:
            bubble.setStyleSheet("""
                QFrame {
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                        stop:0 #6c63ff, stop:1 #4f46e5);
                    border-radius: 16px 4px 16px 16px;
                }
            """)
        else:
            bubble.setStyleSheet("""
                QFrame {
                    background: #1a1a3e;
                    border: 1px solid #2a2a5a;
                    border-radius: 4px 16px 16px 16px;
                }
            """)

        bubble_layout = QVBoxLayout(bubble)
        bubble_layout.setContentsMargins(14, 10, 14, 10)
        bubble_layout.setSpacing(4)

        self._text = QLabel("")
        self._text.setWordWrap(True)
        self._text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self._text.setStyleSheet(
            "color: #ffffff; font-size: 13px; background: transparent; line-height: 1.5;"
            if self._is_user else
            "color: #e0e0ff; font-size: 13px; background: transparent; line-height: 1.5;"
        )
        self._text.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        time_lbl = QLabel(QDateTime.currentDateTime().toString("hh:mm"))
        time_lbl.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 9px; background: transparent;")
        time_lbl.setAlignment(
            Qt.AlignmentFlag.AlignRight if self._is_user else Qt.AlignmentFlag.AlignLeft
        )

        bubble_layout.addWidget(self._text)
        bubble_layout.addWidget(time_lbl)
        # No fixed max width — let the layout handle it proportionally
        bubble.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)

        if self._is_user:
            layout.addStretch()
            layout.addWidget(bubble)
            layout.addWidget(avatar)
        else:
            layout.addWidget(avatar)
            layout.addWidget(bubble)
            layout.addStretch()

    def set_text(self, text: str) -> None:
        self._full_text = text
        self._text.setText(text)

    def append_text(self, text: str) -> None:
        self._full_text += text
        self._text.setText(self._full_text)

    def get_text(self) -> str:
        return self._full_text


# ── Chips de Sugerencias ───────────────────────────────────────────────────

class _SuggestionChips(QWidget):
    suggestion_clicked = Signal(str)

    def __init__(self, suggestions: list[str], parent=None):
        super().__init__(parent)
        outer = QHBoxLayout(self)
        outer.setContentsMargins(46, 2, 8, 6)
        outer.setSpacing(0)

        # Wrap chips in a frame that respects the available width
        chips_widget = QWidget()
        chips_widget.setStyleSheet("background: transparent;")
        flow = QHBoxLayout(chips_widget)
        flow.setContentsMargins(0, 0, 0, 0)
        flow.setSpacing(8)
        for text in suggestions[:3]:
            btn = QPushButton(f"💬 {text}")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
            btn.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    border: 1px solid #3a3a7a;
                    border-radius: 14px;
                    color: #9999cc;
                    font-size: 11px;
                    padding: 4px 12px;
                }
                QPushButton:hover {
                    background: #6c63ff18;
                    border-color: #6c63ff;
                    color: #e0e0ff;
                }
            """)
            btn.clicked.connect(lambda checked, t=text: self.suggestion_clicked.emit(t))
            flow.addWidget(btn)
        flow.addStretch()
        outer.addWidget(chips_widget)


# ── Indicador de Escritura ─────────────────────────────────────────────────

class _TypingIndicator(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(46, 4, 8, 4)
        layout.setSpacing(6)

        avatar = QLabel("🤖")
        avatar.setStyleSheet("font-size: 20px;")
        avatar.setFixedWidth(32)

        bubble = QFrame()
        bubble.setStyleSheet("""
            QFrame {
                background: #1a1a3e;
                border: 1px solid #2a2a5a;
                border-radius: 4px 16px 16px 16px;
                padding: 2px;
            }
        """)
        bubble.setFixedSize(56, 32)
        b_layout = QHBoxLayout(bubble)
        b_layout.setContentsMargins(10, 4, 10, 4)
        self._dots = QLabel("● ● ●")
        self._dots.setStyleSheet("color: #6c63ff; font-size: 10px; letter-spacing: 3px;")
        b_layout.addWidget(self._dots)

        layout.addWidget(avatar)
        layout.addWidget(bubble)
        layout.addStretch()

        self._step = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate)
        self._timer.start(400)

    def _animate(self):
        frames = ["●      ", "●  ●   ", "●  ●  ●"]
        self._dots.setText(frames[self._step % 3])
        self._step += 1

    def stop(self):
        self._timer.stop()


# ── Chat Widget Principal ──────────────────────────────────────────────────

class ChatWidget(QWidget):
    """Widget de chat con pantalla de bienvenida estática (estilo ChatGPT)."""

    message_sent = Signal(str)
    tool_button_clicked = Signal(str)

    TOOL_BUTTONS = [
        ("📊", "canvas",       "#6c63ff", "Generar Canvas"),
        ("❤️", "empathy",      "#f87171", "Mapa de Empatía"),
        ("👤", "customer_map", "#60a5fa", "Mapa del Cliente"),
        ("💎", "value_prop",   "#4ade80", "Propuesta de Valor"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._bubbles: list[_MessageBubble] = []
        self._current_ai_bubble: _MessageBubble | None = None
        self._typing_indicator: _TypingIndicator | None = None
        self._current_progress_card: _GenerationProgressCard | None = None
        self._conversation_started = False
        self._stream_started = False
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Stack: Welcome vs Conversation ─────────────────────────
        self._stack = QStackedWidget()

        # Página 0: Welcome screen
        self._welcome = _WelcomeScreen()
        self._welcome.suggestion_clicked.connect(self._on_suggestion_from_welcome)
        self._stack.addWidget(self._welcome)

        # Página 1: Área de mensajes
        messages_page = QWidget()
        messages_page.setStyleSheet("background: transparent;")
        messages_page_layout = QVBoxLayout(messages_page)
        messages_page_layout.setContentsMargins(0, 0, 0, 0)

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setStyleSheet("""
            QScrollArea { border: none; background: transparent; }
            QScrollBar:vertical {
                background: #0d0d1a; width: 6px; border-radius: 3px;
            }
            QScrollBar::handle:vertical { background: #3a3a6a; border-radius: 3px; }
        """)

        self._messages_container = QWidget()
        self._messages_container.setStyleSheet("background: transparent;")
        self._messages_layout = QVBoxLayout(self._messages_container)
        self._messages_layout.setContentsMargins(8, 16, 8, 16)
        self._messages_layout.setSpacing(4)
        self._messages_layout.addStretch()

        self._scroll.setWidget(self._messages_container)
        messages_page_layout.addWidget(self._scroll)
        self._stack.addWidget(messages_page)

        root.addWidget(self._stack, stretch=1)

        # ── Separador ───────────────────────────────────────────────
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #1e1e4a; max-height: 1px;")
        root.addWidget(sep)

        # ── Input area ──────────────────────────────────────────────
        input_area = QFrame()
        input_area.setStyleSheet("background: #0d0d1f;")
        input_layout = QVBoxLayout(input_area)
        input_layout.setContentsMargins(12, 8, 12, 12)
        input_layout.setSpacing(8)

        # Botones de herramientas
        tools_row = QHBoxLayout()
        tools_row.setSpacing(6)
        for emoji, tool_id, color, label in self.TOOL_BUTTONS:
            btn = QPushButton(f"{emoji}  {label}")
            btn.setFixedHeight(28)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {color}15;
                    border: 1px solid {color}55;
                    border-radius: 8px;
                    color: {color};
                    font-size: 11px;
                    font-weight: 600;
                    padding: 0 10px;
                }}
                QPushButton:hover {{ background: {color}30; border-color: {color}; }}
            """)
            btn.clicked.connect(lambda checked, t=tool_id: self.tool_button_clicked.emit(t))
            tools_row.addWidget(btn)
        tools_row.addStretch()
        input_layout.addLayout(tools_row)

        # Texto + Enviar
        msg_row = QHBoxLayout()
        msg_row.setSpacing(8)

        self._input = QTextEdit()
        self._input.setFixedHeight(50)
        self._input.setPlaceholderText("Escribe un mensaje... (Enter para enviar, Shift+Enter para nueva línea)")
        self._input.setStyleSheet("""
            QTextEdit {
                background: #1a1a3e;
                border: 1px solid #3a3a6a;
                border-radius: 12px;
                color: #e8e8ff;
                font-size: 13px;
                padding: 10px 14px;
            }
            QTextEdit:focus { border-color: #6c63ff; }
        """)
        self._input.installEventFilter(self)

        send_btn = QPushButton("➤")
        send_btn.setFixedSize(50, 50)
        send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        send_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #6c63ff, stop:1 #4f46e5);
                border-radius: 12px;
                color: white;
                font-size: 20px;
                font-weight: bold;
            }
            QPushButton:hover { background: #7c73ff; }
        """)
        send_btn.clicked.connect(self._on_send)

        msg_row.addWidget(self._input)
        msg_row.addWidget(send_btn)
        input_layout.addLayout(msg_row)
        root.addWidget(input_area)

    def eventFilter(self, obj, event):
        from PySide6.QtCore import QEvent
        if obj is self._input and event.type() == QEvent.Type.KeyPress:
            if (event.key() == Qt.Key.Key_Return and
                    not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier)):
                self._on_send()
                return True
        return super().eventFilter(obj, event)

    def _on_send(self) -> None:
        text = self._input.toPlainText().strip()
        if text:
            self._input.clear()
            self._start_conversation(text)

    def _on_suggestion_from_welcome(self, text: str) -> None:
        self._start_conversation(text)

    def _start_conversation(self, text: str) -> None:
        """Transiciona de la bienvenida al chat y envía el primer mensaje."""
        if not self._conversation_started:
            self._conversation_started = True
            self._stack.setCurrentIndex(1)  # switch to chat view
        self.add_user_message(text)
        self.message_sent.emit(text)

    # ── API pública ─────────────────────────────────────────────────

    def add_user_message(self, text: str) -> None:
        bubble = _MessageBubble("user")
        bubble.set_text(text)
        self._add_widget_to_chat(bubble)
        self._bubbles.append(bubble)

    def start_ai_message(self) -> None:
        if self._typing_indicator:
            return
        self._typing_indicator = _TypingIndicator()
        self._add_widget_to_chat(self._typing_indicator)
        self._scroll_to_bottom()

    def start_ai_stream(self) -> None:
        if self._stream_started:
            return
        self._stream_started = True

        # Eliminar typing indicator
        if self._typing_indicator:
            self._typing_indicator.stop()
            self._messages_layout.removeWidget(self._typing_indicator)
            self._typing_indicator.deleteLater()
            self._typing_indicator = None

        self._current_ai_bubble = _MessageBubble("assistant")
        self._add_widget_to_chat(self._current_ai_bubble)

    def append_ai_token(self, token: str) -> None:
        if self._current_ai_bubble:
            self._current_ai_bubble.append_text(token)
            self._scroll_to_bottom()

    def finish_ai_message(self, clean_text: str, suggestions: list[str]) -> None:
        self._stream_started = False
        if self._current_ai_bubble:
            self._current_ai_bubble.set_text(clean_text)
            self._current_ai_bubble = None
        if suggestions:
            chips = _SuggestionChips(suggestions)
            chips.suggestion_clicked.connect(self._on_suggestion_clicked)
            self._add_widget_to_chat(chips)
        self._scroll_to_bottom()

    # ── Progreso de generación de herramientas ────────────────

    def show_tool_generation(self, tool: str) -> None:
        """Muestra la tarjeta de progreso en el chat al iniciar generación."""
        if not self._conversation_started:
            self._conversation_started = True
            self._stack.setCurrentIndex(1)
        card = _GenerationProgressCard(tool)
        self._current_progress_card = card
        # Wrap in HBox para alinear con los mensajes de la IA
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        wl = QHBoxLayout(wrapper)
        wl.setContentsMargins(46, 2, 8, 2)
        wl.addWidget(card)
        wl.addStretch()
        self._add_widget_to_chat(wrapper)
        # Guardar referencia al wrapper para poder acceder al card
        card._wrapper = wrapper

    def update_tool_progress(self, current: int, total: int, field_label: str) -> None:
        if self._current_progress_card:
            self._current_progress_card.update_progress(current, field_label)

    def complete_tool_generation(self) -> None:
        if self._current_progress_card:
            self._current_progress_card.mark_complete()
            self._current_progress_card = None
            self._scroll_to_bottom()

    def add_ai_followup(self, message: str, suggestions: list[str]) -> None:
        """Añade mensaje de la IA directamente (sin llamada al LLM)."""
        bubble = _MessageBubble("assistant")
        bubble.set_text(message)
        self._add_widget_to_chat(bubble)
        if suggestions:
            chips = _SuggestionChips(suggestions)
            chips.suggestion_clicked.connect(self._on_suggestion_clicked)
            self._add_widget_to_chat(chips)
        self._scroll_to_bottom()

    def send_quick_message(self, text: str) -> None:
        self._start_conversation(text)

    def _on_suggestion_clicked(self, text: str) -> None:
        self._input.setPlainText(text)
        self._on_send()

    def _add_widget_to_chat(self, widget: QWidget) -> None:
        self._messages_layout.insertWidget(
            self._messages_layout.count() - 1, widget
        )
        self._scroll_to_bottom()

    def _scroll_to_bottom(self) -> None:
        QTimer.singleShot(20, lambda: self._scroll.verticalScrollBar().setValue(
            self._scroll.verticalScrollBar().maximum()
        ))
