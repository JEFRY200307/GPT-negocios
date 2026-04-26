"""
Widget: Mapa de Empatía — Layout en cruz (referencia Osterwalder/Thinkers Co.)
       [PIENSA Y SIENTE]
[OYE] [  PERSONA  ] [VE]
       [DICE Y HACE]
[ESFUERZOS] | [RESULTADOS]
"""
import logging
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QFrame, QGridLayout, QPushButton, QFileDialog, QSizePolicy,
)
from PySide6.QtCore import Qt, Slot

from src.domain.entities.empathy_map import EmpathyMap

logger = logging.getLogger(__name__)


class _EmpathySection(QFrame):
    """Sección individual del Mapa de Empatía."""

    def __init__(self, title: str, subtitle: str, emoji: str,
                 accent: str = "#6c63ff", parent=None):
        super().__init__(parent)
        self.field_name = ""
        self.setObjectName("canvas_card")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(f"""
            QFrame#canvas_card {{
                background-color: #111126;
                border: 1px solid {accent}55;
                border-radius: 10px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)

        header = QHBoxLayout()
        el = QLabel(emoji)
        el.setStyleSheet("font-size: 20px;")
        el.setFixedWidth(28)
        vl = QVBoxLayout()
        t = QLabel(title)
        t.setStyleSheet(f"font-size: 11px; font-weight: 800; color: {accent}; letter-spacing: 1px;")
        s = QLabel(subtitle)
        s.setStyleSheet("font-size: 9px; color: #666688;")
        s.setWordWrap(True)
        vl.addWidget(t)
        vl.addWidget(s)
        vl.setSpacing(1)
        header.addWidget(el)
        header.addLayout(vl)
        header.addStretch()

        self._editor = QTextEdit()
        self._editor.setPlaceholderText("Generando con IA...")
        self._editor.setStyleSheet("""
            QTextEdit {
                border: none; background: transparent;
                font-size: 12px; color: #ccccee; padding: 0;
            }
        """)

        layout.addLayout(header)
        layout.addWidget(self._editor, stretch=1)

    def set_content(self, text: str) -> None:
        self._editor.setPlainText(text)

    def clear_for_typing(self) -> None:
        self._editor.clear()

    def append_token(self, token: str) -> None:
        from PySide6.QtGui import QTextCursor
        cursor = self._editor.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(token)
        self._editor.setTextCursor(cursor)


class _PersonaCenter(QFrame):
    """Cara central del Mapa de Empatía."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(170, 170)
        self.setStyleSheet("""
            QFrame {
                background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                    stop:0 #2a1a5e, stop:0.7 #14142b, stop:1 #0d0d1a);
                border: 2px solid #6c63ff;
                border-radius: 85px;
            }
        """)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(2)

        face = QLabel("🧍")
        face.setStyleSheet("font-size: 48px;")
        face.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._label = QLabel("PERSONA")
        self._label.setStyleSheet(
            "font-size: 10px; font-weight: 800; color: #6c63ff; letter-spacing: 2px;"
        )
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._name = QLabel("")
        self._name.setStyleSheet("font-size: 11px; color: #aaaacc; font-weight: 600;")
        self._name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._name.setWordWrap(True)

        layout.addWidget(face)
        layout.addWidget(self._label)
        layout.addWidget(self._name)

    def set_persona(self, name: str) -> None:
        short = (name[:22] + "…") if len(name) > 22 else name
        self._name.setText(short)


class EmpathyWidget(QWidget):
    """Mapa de Empatía con layout en cruz y efecto typewriter."""

    def __init__(self, state_manager, parent=None):
        super().__init__(parent)
        self._state = state_manager
        self._sections: dict[str, _EmpathySection] = {}
        self._build_ui()
        self._connect_signals()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)

        # ── Título ─────────────────────────────────────────────────
        title_bar = QHBoxLayout()
        title = QLabel("Mapa de Empatía")
        title.setStyleSheet("font-size: 18px; font-weight: 800; color: #ffffff;")
        sub = QLabel("Se genera automáticamente después del Canvas")
        sub.setStyleSheet("font-size: 11px; color: #8888aa;")
        export_btn = QPushButton("📸  Exportar imagen")
        export_btn.setFixedSize(160, 32)
        export_btn.setStyleSheet("""
            QPushButton { background:transparent; border:1px solid #6c63ff;
                border-radius:8px; color:#6c63ff; font-size:11px; font-weight:700; }
            QPushButton:hover { background:#1a1a4e; }
        """)
        export_btn.clicked.connect(self._export_image)
        title_bar.addWidget(title)
        title_bar.addWidget(sub)
        title_bar.addStretch()
        title_bar.addWidget(export_btn)
        root.addLayout(title_bar)

        # ── Banda de persona ────────────────────────────────────────
        self._persona_bar = QFrame()
        self._persona_bar.setFixedHeight(36)
        self._persona_bar.setStyleSheet("""
            QFrame { background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #6c63ff44, stop:1 #00d4ff44);
                border: 1px solid #6c63ff66; border-radius: 8px; }
        """)
        pb_layout = QHBoxLayout(self._persona_bar)
        pb_layout.setContentsMargins(12, 0, 12, 0)
        self._persona_label = QLabel("👤  Cliente objetivo: (se llenará automáticamente)")
        self._persona_label.setStyleSheet("font-size: 12px; color: #ccccee;")
        pb_layout.addWidget(self._persona_label)
        root.addWidget(self._persona_bar)

        # ── Contenido principal: Cruz ───────────────────────────────
        cross_grid = QGridLayout()
        cross_grid.setSpacing(8)

        # CENTRO
        self._persona_center = _PersonaCenter()
        center_wrap = QWidget()
        center_layout = QVBoxLayout(center_wrap)
        center_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.addWidget(self._persona_center, alignment=Qt.AlignmentFlag.AlignCenter)

        # ARRIBA — Piensa y Siente
        think = _EmpathySection(
            "¿QUÉ PIENSA Y SIENTE?", "Lo que realmente importa · Preocupaciones · Aspiraciones",
            "🧠", "#a78bfa"
        )
        self._sections["think_feel"] = think

        # IZQUIERDA — Oye
        hear = _EmpathySection(
            "¿QUÉ OYE?", "Amigos · Jefe · Personas influyentes", "👂", "#60a5fa"
        )
        self._sections["hear"] = hear

        # DERECHA — Ve
        see = _EmpathySection(
            "¿QUÉ VE?", "Entorno · Amigos · Oferta del mercado", "👁️", "#34d399"
        )
        self._sections["see"] = see

        # ABAJO — Dice y Hace
        say_do = _EmpathySection(
            "¿QUÉ DICE Y HACE?", "Actitud en público · Aspecto · Comportamiento hacia los demás",
            "💬", "#f59e0b"
        )
        self._sections["say_do"] = say_do

        # Colocar en grid (col 0=oye, col1=centro, col2=ve)
        cross_grid.addWidget(think,       0, 0, 1, 3)  # fila 0, span 3 cols
        cross_grid.addWidget(hear,        1, 0, 1, 1)  # fila 1, col 0
        cross_grid.addWidget(center_wrap, 1, 1, 1, 1)  # fila 1, col 1
        cross_grid.addWidget(see,         1, 2, 1, 1)  # fila 1, col 2
        cross_grid.addWidget(say_do,      2, 0, 1, 3)  # fila 2, span 3 cols

        cross_grid.setColumnStretch(0, 1)
        cross_grid.setColumnStretch(1, 0)
        cross_grid.setColumnStretch(2, 1)
        cross_grid.setRowStretch(0, 1)
        cross_grid.setRowStretch(1, 0)
        cross_grid.setRowStretch(2, 1)

        root.addLayout(cross_grid, stretch=3)

        # ── Fila inferior: Esfuerzos | Resultados ──────────────────
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(8)

        pains = _EmpathySection(
            "ESFUERZOS", "Miedos · Frustraciones · Obstáculos", "😰", "#f87171"
        )
        self._sections["pains"] = pains

        # Separador vertical
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("color: #2a2a5a;")
        sep.setFixedWidth(2)

        gains = _EmpathySection(
            "RESULTADOS", "Deseos/necesidades · Medida del éxito · Beneficios esperados",
            "🌟", "#4ade80"
        )
        self._sections["gains"] = gains

        bottom_row.addWidget(pains, stretch=1)
        bottom_row.addWidget(sep)
        bottom_row.addWidget(gains, stretch=1)
        root.addLayout(bottom_row, stretch=2)

    def _connect_signals(self) -> None:
        self._state.empathy_updated.connect(self._on_empathy_updated)
        self._state.canvas_updated.connect(self._on_canvas_updated)
        self._state.empathy_field_started.connect(self._on_field_started)
        self._state.empathy_token_appended.connect(self._on_token_appended)

    @Slot(object)
    def _on_empathy_updated(self, em: EmpathyMap) -> None:
        for field, section in self._sections.items():
            section.set_content(getattr(em, field, ""))

    @Slot(object)
    def _on_canvas_updated(self, canvas) -> None:
        seg = canvas.customer_segments
        if seg:
            short = (seg[:90] + "…") if len(seg) > 90 else seg
            self._persona_label.setText(f"👤  Cliente objetivo: {short}")

    @Slot(str)
    def _on_field_started(self, field_name: str) -> None:
        if field_name in self._sections:
            self._sections[field_name].clear_for_typing()
            if field_name == "think_feel":
                self._persona_center.set_persona("Generando...")

    @Slot(str, str)
    def _on_token_appended(self, field_name: str, token: str) -> None:
        if field_name in self._sections:
            self._sections[field_name].append_token(token)

    def _export_image(self) -> None:
        from PySide6.QtCore import QDateTime
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Exportar Mapa de Empatía",
            f"Mapa_Empatia_{QDateTime.currentDateTime().toString('yyyyMMdd_HHmmss')}.png",
            "Imágenes PNG (*.png)"
        )
        if filepath:
            self.grab().save(filepath, "PNG")
            logger.info("📸 Mapa de Empatía exportado: %s", filepath)
