"""
Widget: Mapa del Cliente (Persona Map) según metodología Thinkers Co.
Layout: Columna izquierda (Características Demográficas) | PERSONA central | Columna derecha (Necesidades/Motivaciones)
"""
import logging
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QTextEdit, QFrame, QSizePolicy, QPushButton, QFileDialog,
)
from PySide6.QtCore import Qt, Slot

from src.domain.entities.customer_journey import CustomerMap

logger = logging.getLogger(__name__)


class _MapCard(QFrame):
    """Bloque de campo editable para el Mapa del Cliente."""

    def __init__(self, label: str, emoji: str, placeholder: str, parent=None):
        super().__init__(parent)
        self.setObjectName("canvas_card")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self._build_ui(label, emoji, placeholder)

    def _build_ui(self, label: str, emoji: str, placeholder: str) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        header = QHBoxLayout()
        emoji_lbl = QLabel(emoji)
        emoji_lbl.setStyleSheet("font-size: 16px;")
        title = QLabel(label.upper())
        title.setStyleSheet("font-size: 9px; font-weight: 700; color: #6c63ff; letter-spacing: 1.2px;")
        header.addWidget(emoji_lbl)
        header.addWidget(title)
        header.addStretch()

        self._editor = QTextEdit()
        self._editor.setPlaceholderText(placeholder)
        self._editor.setStyleSheet("""
            QTextEdit {
                border: none;
                background: transparent;
                font-size: 12px;
                color: #ccccee;
                padding: 0;
            }
        """)
        layout.addLayout(header)
        layout.addWidget(self._editor, stretch=1)

    def set_content(self, text: str) -> None:
        self._editor.setPlainText(text)

    def get_content(self) -> str:
        return self._editor.toPlainText()

    def clear_for_typing(self) -> None:
        self._editor.clear()

    def append_token(self, token: str) -> None:
        from PySide6.QtGui import QTextCursor
        cursor = self._editor.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(token)
        self._editor.setTextCursor(cursor)


class _PersonaCenter(QFrame):
    """Círculo central con el nombre y descripción de la Persona."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(180)
        self.setStyleSheet("""
            QFrame {
                background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                    stop:0 #2a1a5e, stop:0.6 #1a0a3e, stop:1 #0d0d1a);
                border: 2px dashed #6c63ff;
                border-radius: 90px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 20)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(8)

        persona_label = QLabel("PERSONA")
        persona_label.setStyleSheet("font-size: 11px; font-weight: 800; color: #6c63ff; letter-spacing: 2px;")
        persona_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._name_editor = QTextEdit()
        self._name_editor.setPlaceholderText("Nombre del arquetipo")
        self._name_editor.setFixedHeight(56)
        self._name_editor.setStyleSheet("""
            QTextEdit {
                border: none;
                background: transparent;
                font-size: 14px;
                font-weight: 700;
                color: #ffffff;
                padding: 0;
                text-align: center;
            }
        """)

        self._desc_editor = QTextEdit()
        self._desc_editor.setPlaceholderText("¿nuestro usuario es el típico...?")
        self._desc_editor.setFixedHeight(64)
        self._desc_editor.setStyleSheet("""
            QTextEdit {
                border: none;
                background: transparent;
                font-size: 10px;
                color: #aaaacc;
                padding: 0;
            }
        """)

        layout.addWidget(persona_label)
        layout.addWidget(self._name_editor)
        layout.addWidget(self._desc_editor)

    def set_name(self, text: str) -> None:
        self._name_editor.setPlainText(text)

    def set_description(self, text: str) -> None:
        self._desc_editor.setPlainText(text)


class CustomerMapWidget(QWidget):
    """
    Widget principal del Mapa del Cliente (Thinkers Co.).

    Layout:
    ┌─────────────────────────────────────────────────────────────────┐
    │ CARACTERÍSTICAS DEMOGRÁFICAS     [PERSONA]   NECESIDADES/MOTIV. │
    │ ┌─────────────────┐              ┌──────┐    ┌────────────────┐ │
    │ │ Caract. Demo.   │              │ Raúl │    │ Trabajo (nec.) │ │
    │ │ Trabajo (demo)  │    ────────▶ │ ...  │◀── │ Alegrías (nec.)│ │
    │ │ Frustraciones   │              └──────┘    │ Frustrac.(nec.)│ │
    │ │ Alegrías        │                          └────────────────┘ │
    │ │ Momento/Escen.  │                                             │
    │ └─────────────────┘                                             │
    └─────────────────────────────────────────────────────────────────┘
    """

    def __init__(self, state_manager, parent=None):
        super().__init__(parent)
        self._state = state_manager
        self._build_ui()
        self._connect_signals()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        # ── Título ────────────────────────────────────────────────
        title_bar = QHBoxLayout()
        title = QLabel("Mapa del Cliente")
        title.setStyleSheet("font-size: 18px; font-weight: 800; color: #ffffff;")
        sub = QLabel("Metodología Thinkers Co. · Persona Mapping")
        sub.setStyleSheet("font-size: 11px; color: #8888aa;")
        title_bar.addWidget(title)
        title_bar.addStretch()
        title_bar.addWidget(sub)

        export_btn = QPushButton("📸  Exportar imagen")
        export_btn.setFixedSize(160, 34)
        export_btn.setStyleSheet("""
            QPushButton { background:transparent; border:1px solid #6c63ff;
                border-radius:8px; color:#6c63ff; font-size:11px; font-weight:700; }
            QPushButton:hover { background:#1a1a4e; }
        """)
        export_btn.clicked.connect(lambda: self._export_image())
        title_bar.addWidget(export_btn)
        root.addLayout(title_bar)

        # ── Cabeceras de columnas ─────────────────────────────────
        header_row = QHBoxLayout()
        left_header = self._col_header(
            "CARACTERÍSTICAS DEMOGRÁFICAS / COMUNIDAD",
            "¿cuál es su edad? ¿cómo es su familia? ¿cuál es su trabajo? ¿nivel cultural? ¿en quién confía?",
            "#6c63ff",
        )
        right_header = self._col_header(
            "NECESIDADES / MOTIVACIONES",
            "¿cuáles son sus Necesidades / Motivaciones en el Momento / Escenario descrito?",
            "#00d4ff",
        )
        header_row.addWidget(left_header, stretch=5)
        header_row.addSpacing(200)  # espacio central para la persona
        header_row.addWidget(right_header, stretch=4)
        root.addLayout(header_row)

        # ── Área principal: 3 columnas ────────────────────────────
        main_row = QHBoxLayout()
        main_row.setSpacing(12)

        # COLUMNA IZQUIERDA
        left_col = QVBoxLayout()
        left_col.setSpacing(8)
        self._demo_card = _MapCard("Características Demográficas", "👥",
            "Edad, profesión, ingresos, familia, nivel cultural, red de apoyo...")
        self._jobs_demo_card = _MapCard("Trabajo del Cliente", "💼",
            "¿Qué tarea u objetivo intenta lograr en su vida diaria?")
        self._frustrations_demo_card = _MapCard("Frustraciones del Cliente", "😣",
            "Obstáculos y problemas en su entorno demográfico...")
        self._joys_demo_card = _MapCard("Alegrías del Cliente", "😊",
            "Satisfacciones y alegrías en su vida cotidiana...")
        self._moment_card = _MapCard("Momento / Escenario", "📍",
            "¿Cuál es el momento/escenario donde lo situamos?")

        for card in [self._demo_card, self._jobs_demo_card,
                     self._frustrations_demo_card, self._joys_demo_card,
                     self._moment_card]:
            left_col.addWidget(card, stretch=1)

        # COLUMNA CENTRAL: Persona
        self._persona_center = _PersonaCenter()

        # COLUMNA DERECHA
        right_col = QVBoxLayout()
        right_col.setSpacing(8)
        self._jobs_needs_card = _MapCard("Trabajo del Cliente", "🎯",
            "¿Qué necesita lograr en ese momento/escenario?")
        self._joys_needs_card = _MapCard("Alegrías del Cliente", "🌟",
            "¿Qué resultados y beneficios desea obtener?")
        self._frustrations_needs_card = _MapCard("Frustraciones del Cliente", "⚡",
            "¿Qué le impide satisfacer sus necesidades?")

        for card in [self._jobs_needs_card, self._joys_needs_card,
                     self._frustrations_needs_card]:
            right_col.addWidget(card, stretch=1)

        # Flechas visuales (simples etiquetas) apuntando a la persona
        left_arrow = QLabel("──────▶")
        left_arrow.setStyleSheet("color: #6c63ff; font-size: 16px; font-weight: bold;")
        left_arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)

        right_arrow = QLabel("◀──────")
        right_arrow.setStyleSheet("color: #00d4ff; font-size: 16px; font-weight: bold;")
        right_arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)

        center_col = QVBoxLayout()
        center_col.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_col.addStretch()
        center_col.addWidget(left_arrow)
        center_col.addWidget(self._persona_center)
        center_col.addWidget(right_arrow)
        center_col.addStretch()

        main_row.addLayout(left_col, stretch=5)
        main_row.addLayout(center_col)
        main_row.addLayout(right_col, stretch=4)
        root.addLayout(main_row, stretch=1)

    def _col_header(self, title: str, subtitle: str, color: str) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {color}22;
                border: 1px solid {color}55;
                border-radius: 6px;
            }}
        """)
        frame.setFixedHeight(44)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(10, 4, 10, 4)
        layout.setSpacing(0)
        t = QLabel(title)
        t.setStyleSheet(f"font-size: 10px; font-weight: 700; color: {color}; letter-spacing: 1px;")
        s = QLabel(subtitle)
        s.setStyleSheet("font-size: 9px; color: #888899;")
        s.setWordWrap(True)
        layout.addWidget(t)
        layout.addWidget(s)
        return frame

    def _connect_signals(self) -> None:
        self._state.cjm_updated.connect(self._on_customer_map_updated)
        self._state.cjm_field_started.connect(self._on_field_started)
        self._state.cjm_token_appended.connect(self._on_token_appended)

    @Slot(str)
    def _on_field_started(self, field_name: str) -> None:
        card = self._get_card(field_name)
        if card:
            card.clear_for_typing()

    @Slot(str, str)
    def _on_token_appended(self, field_name: str, token: str) -> None:
        card = self._get_card(field_name)
        if card:
            card.append_token(token)

    def _get_card(self, field_name: str):
        mapping = {
            "demographic_characteristics": self._demo_card,
            "customer_jobs_demo": self._jobs_demo_card,
            "frustrations_demo": self._frustrations_demo_card,
            "joys_demo": self._joys_demo_card,
            "moment_scenario": self._moment_card,
            "customer_jobs_needs": self._jobs_needs_card,
            "joys_needs": self._joys_needs_card,
            "frustrations_needs": self._frustrations_needs_card,
        }
        return mapping.get(field_name)

    @Slot(object)
    def _on_customer_map_updated(self, customer_map: CustomerMap) -> None:
        self._persona_center.set_name(customer_map.persona_name)
        self._persona_center.set_description(customer_map.persona_description)
        self._demo_card.set_content(customer_map.demographic_characteristics)
        self._jobs_demo_card.set_content(customer_map.customer_jobs_demo)
        self._frustrations_demo_card.set_content(customer_map.frustrations_demo)
        self._joys_demo_card.set_content(customer_map.joys_demo)
        self._moment_card.set_content(customer_map.moment_scenario)
        self._jobs_needs_card.set_content(customer_map.customer_jobs_needs)
        self._joys_needs_card.set_content(customer_map.joys_needs)
        self._frustrations_needs_card.set_content(customer_map.frustrations_needs)

    def _export_image(self) -> None:
        from PySide6.QtCore import QDateTime
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Exportar Mapa del Cliente",
            f"Mapa_Cliente_{QDateTime.currentDateTime().toString('yyyyMMdd_HHmmss')}.png",
            "Imágenes PNG (*.png)"
        )
        if filepath:
            self.grab().save(filepath, "PNG")
            import logging
            logging.getLogger(__name__).info("📸 Mapa del Cliente exportado: %s", filepath)
