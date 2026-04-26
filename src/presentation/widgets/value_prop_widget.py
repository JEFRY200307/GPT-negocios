"""
Widget: Propuesta de Valor — Layout Strategyzer
  Izquierda: Cuadrado con secciones (Productos | Creadores | Aliviadores)
  Derecha:   Círculo con sectores (Alegrías | Tareas | Frustraciones)
Soporta token streaming campo a campo.
"""
import logging
import math
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QFrame, QPushButton, QFileDialog, QSizePolicy,
)
from PySide6.QtCore import Qt, Slot, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPainterPath

from src.domain.entities.value_proposition import ValueProposition

logger = logging.getLogger(__name__)


class _TextPanel(QFrame):
    """Panel de texto editable con etiqueta."""

    def __init__(self, title: str, subtitle: str, emoji: str, accent: str, parent=None):
        super().__init__(parent)
        self.setObjectName("canvas_card")
        self.setStyleSheet(f"""
            QFrame#canvas_card {{
                background: #111126; border: 1px solid {accent}55; border-radius: 8px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        hdr = QHBoxLayout()
        e = QLabel(emoji)
        e.setStyleSheet("font-size: 16px;")
        e.setFixedWidth(24)
        tl = QLabel(title)
        tl.setStyleSheet(f"font-size: 10px; font-weight: 800; color: {accent}; letter-spacing: 1px;")
        sl = QLabel(subtitle)
        sl.setStyleSheet("font-size: 9px; color: #666688;")
        hdr.addWidget(e)
        v = QVBoxLayout()
        v.setSpacing(0)
        v.addWidget(tl)
        v.addWidget(sl)
        hdr.addLayout(v)
        hdr.addStretch()
        layout.addLayout(hdr)

        self._editor = QTextEdit()
        self._editor.setPlaceholderText("Generando con IA...")
        self._editor.setStyleSheet("""
            QTextEdit { border:none; background:transparent;
                font-size:12px; color:#ccccee; padding:0; }
        """)
        layout.addWidget(self._editor, stretch=1)

    def set_items(self, items: list[str]) -> None:
        self._editor.setPlainText("• " + "\n• ".join(items) if items else "")

    def set_text(self, text: str) -> None:
        self._editor.setPlainText(text)

    def clear_for_typing(self) -> None:
        self._editor.clear()

    def append_token(self, token: str) -> None:
        from PySide6.QtGui import QTextCursor
        cursor = self._editor.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(token)
        self._editor.setTextCursor(cursor)


class _VPDiagramWidget(QWidget):
    """
    Dibuja el diagrama Strategyzer:
      Izquierda: Cuadrado con diagonales (3 zonas)
      Derecha:   Círculo con 3 sectores de 120°
    Solo geometría — los textos están en _TextPanel superpuestos.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        sq_size = min(w * 0.44, h * 0.85)
        sq_x = w * 0.02
        sq_y = (h - sq_size) / 2

        # ── CUADRADO ──────────────────────────────────────────────
        sq_rect = QRectF(sq_x, sq_y, sq_size, sq_size)
        p.setPen(QPen(QColor("#6c63ff"), 2))
        p.setBrush(QBrush(QColor("#0d0d1f")))
        p.drawRect(sq_rect)

        # Diagonales
        p.setPen(QPen(QColor("#2a2a5a"), 1.5))
        cx = sq_x + sq_size / 2
        cy = sq_y + sq_size / 2
        p.drawLine(QPointF(sq_x, sq_y), QPointF(sq_x + sq_size, sq_y + sq_size))
        p.drawLine(QPointF(sq_x + sq_size, sq_y), QPointF(sq_x, sq_y + sq_size))

        # ── FLECHA CENTRAL ────────────────────────────────────────
        mid_x = w * 0.5
        p.setPen(QPen(QColor("#6c63ff"), 2))
        p.drawLine(QPointF(sq_x + sq_size + 4, h / 2), QPointF(mid_x - 4, h / 2))
        # flecha
        p.setBrush(QBrush(QColor("#6c63ff")))
        arr = QPainterPath()
        arr.moveTo(mid_x - 4, h / 2 - 6)
        arr.lineTo(mid_x + 10, h / 2)
        arr.lineTo(mid_x - 4, h / 2 + 6)
        arr.closeSubpath()
        p.drawPath(arr)

        # ── CÍRCULO ───────────────────────────────────────────────
        circ_d = min(w * 0.42, h * 0.82)
        circ_x = w * 0.54
        circ_y = (h - circ_d) / 2
        circ_rect = QRectF(circ_x, circ_y, circ_d, circ_d)

        # Sectores (3 × 120°)
        sector_colors = [
            QColor("#6c63ff22"),  # Alegrías — top
            QColor("#f59e0b22"),  # Tareas — right
            QColor("#f8717122"),  # Frustraciones — bottom-left
        ]
        sector_borders = [QColor("#6c63ff88"), QColor("#f59e0b88"), QColor("#f8717188")]
        start_angles = [90, 90 - 120, 90 - 240]  # Qt: 0=3h, cc-positive

        for i in range(3):
            p.setBrush(QBrush(sector_colors[i]))
            p.setPen(QPen(sector_borders[i], 1.5))
            p.drawPie(circ_rect, int(start_angles[i] * 16), int(120 * 16))

        # Borde exterior del círculo
        p.setPen(QPen(QColor("#6c63ff"), 2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(circ_rect)

        p.end()


class ValuePropositionWidget(QWidget):
    """Propuesta de Valor con layout Strategyzer (cuadrado + círculo)."""

    def __init__(self, state_manager, parent=None):
        super().__init__(parent)
        self._state = state_manager
        self._panels: dict[str, _TextPanel] = {}
        self._build_ui()
        self._connect_signals()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)

        # ── Título ─────────────────────────────────────────────────
        title_bar = QHBoxLayout()
        t = QLabel("Propuesta de Valor")
        t.setStyleSheet("font-size: 18px; font-weight: 800; color: #ffffff;")
        sub = QLabel("Value Proposition Canvas · Strategyzer")
        sub.setStyleSheet("font-size: 11px; color: #8888aa;")
        eb = QPushButton("📸  Exportar imagen")
        eb.setFixedSize(160, 32)
        eb.setStyleSheet("""
            QPushButton { background:transparent; border:1px solid #6c63ff;
                border-radius:8px; color:#6c63ff; font-size:11px; font-weight:700; }
            QPushButton:hover { background:#1a1a4e; }
        """)
        eb.clicked.connect(self._export_image)
        title_bar.addWidget(t)
        title_bar.addWidget(sub)
        title_bar.addStretch()
        title_bar.addWidget(eb)
        root.addLayout(title_bar)

        # ── Cabeceras de columnas ───────────────────────────────────
        header_row = QHBoxLayout()
        lh = self._col_header("PROPUESTA DE VALOR", "#6c63ff")
        rh = self._col_header("SEGMENTO DE CLIENTES", "#f59e0b")
        header_row.addWidget(lh, stretch=1)
        header_row.addWidget(rh, stretch=1)
        root.addLayout(header_row)

        # ── Área principal ──────────────────────────────────────────
        main_row = QHBoxLayout()
        main_row.setSpacing(0)

        # LADO IZQUIERDO (Cuadrado) — 3 zonas
        left_col = QVBoxLayout()
        left_col.setSpacing(6)

        p_products = _TextPanel("PRODUCTOS Y SERVICIOS",
            "Lo que ofrecemos al cliente", "🎁", "#6c63ff")
        p_creators = _TextPanel("CREADORES DE ALEGRÍAS",
            "Cómo creamos beneficios", "✨", "#4ade80")
        p_relievers = _TextPanel("ALIVIADORES DE FRUSTRACIONES",
            "Cómo eliminamos dolores", "💊", "#fbbf24")
        self._panels["products_services"] = p_products
        self._panels["gain_creators"] = p_creators
        self._panels["pain_relievers"] = p_relievers

        left_col.addWidget(p_products, stretch=1)
        left_col.addWidget(p_creators, stretch=1)
        left_col.addWidget(p_relievers, stretch=1)

        # LADO DERECHO (Círculo) — 3 sectores
        right_col = QVBoxLayout()
        right_col.setSpacing(6)

        p_gains = _TextPanel("ALEGRÍAS DEL CLIENTE",
            "Resultados y beneficios deseados", "😊", "#6c63ff")
        p_jobs = _TextPanel("TAREAS DEL CLIENTE",
            "Lo que intenta lograr", "💼", "#f59e0b")
        p_pains = _TextPanel("FRUSTRACIONES",
            "Miedos, obstáculos y riesgos", "😰", "#f87171")
        self._panels["gains"] = p_gains
        self._panels["customer_jobs"] = p_jobs
        self._panels["pains"] = p_pains

        right_col.addWidget(p_gains, stretch=1)
        right_col.addWidget(p_jobs, stretch=1)
        right_col.addWidget(p_pains, stretch=1)

        main_row.addLayout(left_col, stretch=1)
        main_row.addSpacing(8)
        main_row.addLayout(right_col, stretch=1)
        root.addLayout(main_row, stretch=1)

    def _col_header(self, title: str, color: str) -> QFrame:
        f = QFrame()
        f.setFixedHeight(32)
        f.setStyleSheet(f"background:{color}22; border:1px solid {color}66; border-radius:6px;")
        lay = QHBoxLayout(f)
        lay.setContentsMargins(12, 0, 12, 0)
        lbl = QLabel(title)
        lbl.setStyleSheet(f"font-size:10px; font-weight:800; color:{color}; letter-spacing:1.5px;")
        lay.addWidget(lbl)
        return f

    def _connect_signals(self) -> None:
        self._state.value_prop_updated.connect(self._on_vp_updated)
        self._state.vp_field_started.connect(self._on_field_started)
        self._state.vp_token_appended.connect(self._on_token_appended)

    @Slot(object)
    def _on_vp_updated(self, vp: ValueProposition) -> None:
        def fmt(items):
            return "• " + "\n• ".join(items) if items else ""
        self._panels["products_services"].set_text(fmt(vp.products_services))
        self._panels["gain_creators"].set_text(fmt(vp.gain_creators))
        self._panels["pain_relievers"].set_text(fmt(vp.pain_relievers))
        self._panels["gains"].set_text(fmt(vp.gains))
        self._panels["customer_jobs"].set_text(fmt(vp.customer_jobs))
        self._panels["pains"].set_text(fmt(vp.pains))

    @Slot(str)
    def _on_field_started(self, field_name: str) -> None:
        if field_name in self._panels:
            self._panels[field_name].clear_for_typing()

    @Slot(str, str)
    def _on_token_appended(self, field_name: str, token: str) -> None:
        if field_name in self._panels:
            self._panels[field_name].append_token(token)

    def _export_image(self) -> None:
        from PySide6.QtCore import QDateTime
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Exportar Propuesta de Valor",
            f"Propuesta_Valor_{QDateTime.currentDateTime().toString('yyyyMMdd_HHmmss')}.png",
            "Imágenes PNG (*.png)"
        )
        if filepath:
            self.grab().save(filepath, "PNG")
            logger.info("📸 Propuesta de Valor exportada: %s", filepath)
