"""
Widget: Business Model Canvas editable con los 9 bloques de Osterwalder.
Cada bloque es un QTextEdit independiente con botón de edición con IA.
"""
import logging
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QTextEdit, QPushButton, QFrame, QLineEdit,
    QDialog, QDialogButtonBox,
)
from PySide6.QtCore import Qt, Slot, Signal

from src.domain.entities.canvas import Canvas

logger = logging.getLogger(__name__)


class CanvasFieldCard(QFrame):
    """Tarjeta editable para un campo del Canvas."""

    edit_requested = Signal(str, str)  # (field_name, instruction)

    def __init__(self, field_name: str, label: str, parent=None):
        super().__init__(parent)
        self.field_name = field_name
        self.setObjectName("canvas_card")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self._build_ui(label)

    def _build_ui(self, label: str) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)

        # Header de la tarjeta
        header = QHBoxLayout()
        lbl = QLabel(label.upper())
        lbl.setObjectName("label_section")
        lbl.setStyleSheet("font-size: 10px; font-weight: 700; color: #6c63ff; letter-spacing: 1.5px;")

        self._ai_btn = QPushButton("✦ IA")
        self._ai_btn.setObjectName("btn_secondary")
        self._ai_btn.setFixedSize(52, 24)
        self._ai_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: 1px solid #6c63ff;
                border-radius: 12px;
                color: #6c63ff;
                font-size: 10px;
                font-weight: 700;
            }
            QPushButton:hover { background-color: #1a1a4e; }
        """)
        self._ai_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._ai_btn.clicked.connect(self._request_ai_edit)
        self._ai_btn.setToolTip(f"Mejorar '{label}' con IA")

        header.addWidget(lbl)
        header.addStretch()
        header.addWidget(self._ai_btn)

        # Área de texto
        self._text_edit = QTextEdit()
        self._text_edit.setPlaceholderText(f"El contenido de {label} aparecerá aquí...")
        self._text_edit.setMinimumHeight(80)
        self._text_edit.setStyleSheet("""
            QTextEdit {
                border: none;
                background: transparent;
                font-size: 12px;
                color: #ccccee;
                padding: 0;
            }
        """)

        layout.addLayout(header)
        layout.addWidget(self._text_edit)

    def set_content(self, text: str) -> None:
        self._text_edit.setPlainText(text)

    def get_content(self) -> str:
        return self._text_edit.toPlainText()

    def clear_for_typing(self) -> None:
        """Limpia el campo y lo prepara para el efecto typewriter."""
        self._text_edit.clear()

    def append_token(self, token: str) -> None:
        """Añade un token al final del texto (efecto typewriter, sin scroll forzado)."""
        cursor = self._text_edit.textCursor()
        from PySide6.QtGui import QTextCursor
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(token)
        self._text_edit.setTextCursor(cursor)

    def set_loading(self, loading: bool) -> None:
        self._ai_btn.setEnabled(not loading)
        if loading:
            self._ai_btn.setText("...")
        else:
            self._ai_btn.setText("✦ IA")

    def _request_ai_edit(self) -> None:
        dialog = _EditInstructionDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            instruction = dialog.get_instruction()
            if instruction:
                self.edit_requested.emit(self.field_name, instruction)


class _EditInstructionDialog(QDialog):
    """Diálogo para capturar la instrucción de mejora del usuario."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Mejorar con IA")
        self.setMinimumWidth(420)
        self.setStyleSheet("background-color: #14142b; color: #e8e8ff;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        label = QLabel("¿Cómo quieres mejorar este campo?")
        label.setStyleSheet("font-size: 14px; font-weight: 600;")

        self._input = QLineEdit()
        self._input.setPlaceholderText(
            "Ej: 'Hazlo más específico para el mercado peruano y agrega ejemplos'"
        )
        self._input.setFixedHeight(42)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(label)
        layout.addWidget(self._input)
        layout.addWidget(buttons)

    def get_instruction(self) -> str:
        return self._input.text().strip()


class CanvasWidget(QWidget):
    """
    Widget principal del Business Model Canvas.
    Muestra los 9 bloques del Canvas de Osterwalder en un grid editable.
    """

    CANVAS_LAYOUT = [
        # (field_name, label, row, col, rowspan, colspan)
        ("key_partnerships",    "Socios Clave",         0, 0, 2, 1),
        ("key_activities",      "Actividades Clave",    0, 1, 1, 1),
        ("value_propositions",  "Propuesta de Valor",   0, 2, 2, 1),
        ("customer_relationships", "Relación Clientes", 0, 3, 1, 1),
        ("customer_segments",   "Segmentos de Clientes",0, 4, 2, 1),
        ("key_resources",       "Recursos Clave",       1, 1, 1, 1),
        ("channels",            "Canales",              1, 3, 1, 1),
        ("cost_structure",      "Estructura de Costos", 2, 0, 1, 2),
        ("revenue_streams",     "Fuentes de Ingreso",   2, 2, 1, 3),
    ]

    def __init__(self, state_manager, parent=None):
        super().__init__(parent)
        self._state = state_manager
        self._cards: dict[str, CanvasFieldCard] = {}
        self._build_ui()
        self._connect_signals()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        # Título + botones
        title_bar = QHBoxLayout()
        title = QLabel("Business Model Canvas")
        title.setStyleSheet("font-size: 18px; font-weight: 800; color: #ffffff;")
        hint = QLabel("Haz clic en ✦ IA en cualquier bloque para mejorarlo de forma individual")
        hint.setStyleSheet("font-size: 11px; color: #8888aa;")

        export_btn = QPushButton("📸  Exportar imagen")
        export_btn.setFixedSize(160, 34)
        export_btn.setStyleSheet("""
            QPushButton { background:transparent; border:1px solid #6c63ff;
                border-radius:8px; color:#6c63ff; font-size:11px; font-weight:700; }
            QPushButton:hover { background:#1a1a4e; }
        """)
        export_btn.clicked.connect(lambda: self._export_image())

        title_bar.addWidget(title)
        title_bar.addStretch()
        title_bar.addWidget(hint)
        title_bar.addSpacing(12)
        title_bar.addWidget(export_btn)
        layout.addLayout(title_bar)

        # Grid del canvas
        grid = QGridLayout()
        grid.setSpacing(8)

        for field_name, label, row, col, rowspan, colspan in self.CANVAS_LAYOUT:
            card = CanvasFieldCard(field_name=field_name, label=label)
            card.edit_requested.connect(self._on_field_edit_requested)
            self._cards[field_name] = card
            grid.addWidget(card, row, col, rowspan, colspan)

        layout.addLayout(grid, stretch=1)

    def _connect_signals(self) -> None:
        self._state.canvas_updated.connect(self._on_canvas_updated)
        self._state.field_updated.connect(self._on_field_updated)
        self._state.canvas_field_started.connect(self._on_field_started)
        self._state.canvas_token_appended.connect(self._on_token_appended)
        self._state.generation_started.connect(self._on_generation_started)
        self._state.generation_finished.connect(self._on_generation_finished)

    @Slot(object)
    def _on_canvas_updated(self, canvas: Canvas) -> None:
        for field_name, card in self._cards.items():
            card.set_content(getattr(canvas, field_name, ""))

    @Slot(str)
    def _on_field_started(self, field_name: str) -> None:
        """Limpia el campo y lo pone en modo typing."""
        if field_name in self._cards:
            self._cards[field_name].clear_for_typing()

    @Slot(str, str)
    def _on_token_appended(self, field_name: str, token: str) -> None:
        """Añade un token al campo — efecto typewriter."""
        if field_name in self._cards:
            self._cards[field_name].append_token(token)

    @Slot(str, str)
    def _on_field_updated(self, field_name: str, new_value: str) -> None:
        if field_name in self._cards:
            self._cards[field_name].set_content(new_value)
            self._cards[field_name].set_loading(False)

    @Slot(str)
    def _on_generation_started(self, message: str) -> None:
        for card in self._cards.values():
            card.set_loading(True)

    @Slot()
    def _on_generation_finished(self) -> None:
        for card in self._cards.values():
            card.set_loading(False)

    @Slot(str, str)
    def _on_field_edit_requested(self, field_name: str, instruction: str) -> None:
        if field_name in self._cards:
            self._cards[field_name].set_loading(True)
        self._state.request_field_edit(field_name, instruction)

    def _export_image(self) -> None:
        from PySide6.QtCore import QDateTime
        from PySide6.QtWidgets import QFileDialog
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Exportar Business Model Canvas",
            f"Business_Model_Canvas_{QDateTime.currentDateTime().toString('yyyyMMdd_HHmmss')}.png",
            "Imágenes PNG (*.png)"
        )
        if filepath:
            self.grab().save(filepath, "PNG")
            import logging
            logging.getLogger(__name__).info("📸 Canvas exportado: %s", filepath)
