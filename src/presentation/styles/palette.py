"""
Tema Qt (QSS) para Osterwalder AI Engine v2.0.
Diseño: Dark mode premium con acentos en púrpura-azul (estética IA).
"""

QSS_THEME = """
/* ═══ VARIABLES DE COLOR ═══
   --bg-primary:    #0d0d1a
   --bg-secondary:  #14142b
   --bg-card:       #1a1a3e
   --accent-1:      #6c63ff   (púrpura principal)
   --accent-2:      #00d4ff   (cian IA)
   --text-primary:  #e8e8ff
   --text-muted:    #8888aa
   --border:        #2a2a5a
   --success:       #00e676
   --warning:       #ffd740
   --error:         #ff5252
*/

/* ── GLOBAL ─────────────────────────────────────── */
QWidget {
    background-color: #0d0d1a;
    color: #e8e8ff;
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #0d0d1a;
}

/* ── TAB WIDGET ─────────────────────────────────── */
QTabWidget::pane {
    border: 1px solid #2a2a5a;
    border-radius: 8px;
    background-color: #14142b;
    padding: 4px;
}

QTabBar::tab {
    background-color: #14142b;
    color: #8888aa;
    border: 1px solid #2a2a5a;
    border-bottom: none;
    border-radius: 6px 6px 0 0;
    padding: 10px 20px;
    margin-right: 2px;
    font-weight: 600;
    font-size: 12px;
    letter-spacing: 0.5px;
}

QTabBar::tab:selected {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #6c63ff, stop:1 #4a42cc);
    color: #ffffff;
    border-color: #6c63ff;
}

QTabBar::tab:hover:!selected {
    background-color: #1a1a3e;
    color: #e8e8ff;
}

/* ── BOTONES ─────────────────────────────────────── */
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6c63ff, stop:1 #00d4ff);
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-weight: 700;
    font-size: 13px;
    letter-spacing: 0.5px;
}

QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #7d75ff, stop:1 #33ddff);
}

QPushButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #5550cc, stop:1 #00aacc);
}

QPushButton:disabled {
    background-color: #2a2a5a;
    color: #555577;
}

QPushButton#btn_secondary {
    background: transparent;
    border: 1px solid #6c63ff;
    color: #6c63ff;
}

QPushButton#btn_secondary:hover {
    background-color: #1a1a4e;
}

/* ── CAMPOS DE TEXTO ─────────────────────────────── */
QTextEdit, QPlainTextEdit {
    background-color: #1a1a3e;
    border: 1px solid #2a2a5a;
    border-radius: 8px;
    color: #e8e8ff;
    padding: 10px;
    selection-background-color: #6c63ff;
    font-size: 13px;
    line-height: 1.6;
}

QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #6c63ff;
    background-color: #1e1e48;
}

QLineEdit {
    background-color: #1a1a3e;
    border: 1px solid #2a2a5a;
    border-radius: 8px;
    color: #e8e8ff;
    padding: 8px 14px;
    selection-background-color: #6c63ff;
    font-size: 13px;
}

QLineEdit:focus {
    border-color: #6c63ff;
}

QLineEdit::placeholder {
    color: #555577;
}

/* ── LABELS ──────────────────────────────────────── */
QLabel {
    color: #e8e8ff;
    background: transparent;
}

QLabel#label_title {
    font-size: 22px;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: 1px;
}

QLabel#label_subtitle {
    font-size: 13px;
    color: #8888aa;
}

QLabel#label_section {
    font-size: 11px;
    font-weight: 700;
    color: #6c63ff;
    text-transform: uppercase;
    letter-spacing: 1.5px;
}

/* ── TARJETAS DE CANVAS ──────────────────────────── */
QFrame#canvas_card {
    background-color: #14142b;
    border: 1px solid #2a2a5a;
    border-radius: 12px;
    padding: 4px;
}

QFrame#canvas_card:hover {
    border-color: #6c63ff;
}

/* ── BARRA DE ESTADO ─────────────────────────────── */
QStatusBar {
    background-color: #0a0a14;
    color: #8888aa;
    border-top: 1px solid #2a2a5a;
    font-size: 11px;
    padding: 4px 8px;
}

/* ── PROGRESS BAR ────────────────────────────────── */
QProgressBar {
    background-color: #1a1a3e;
    border: none;
    border-radius: 4px;
    height: 6px;
    text-align: center;
    color: transparent;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6c63ff, stop:1 #00d4ff);
    border-radius: 4px;
}

/* ── SCROLL BARS ─────────────────────────────────── */
QScrollBar:vertical {
    background: #0d0d1a;
    width: 8px;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background: #2a2a5a;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #6c63ff;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}

/* ── MENU & TOOLBAR ──────────────────────────────── */
QMenuBar {
    background-color: #0a0a14;
    color: #e8e8ff;
    border-bottom: 1px solid #2a2a5a;
}

QMenuBar::item:selected {
    background-color: #1a1a3e;
    border-radius: 4px;
}

QMenu {
    background-color: #14142b;
    border: 1px solid #2a2a5a;
    border-radius: 8px;
    padding: 4px;
}

QMenu::item {
    padding: 8px 20px;
    border-radius: 4px;
}

QMenu::item:selected {
    background-color: #1a1a4e;
    color: #6c63ff;
}

/* ── TOOLTIP ─────────────────────────────────────── */
QToolTip {
    background-color: #1a1a3e;
    color: #e8e8ff;
    border: 1px solid #6c63ff;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
}

/* ── SEPARADORES ─────────────────────────────────── */
QFrame[frameShape="4"],
QFrame[frameShape="5"] {
    color: #2a2a5a;
}

/* ── DIALOG ──────────────────────────────────────── */
QDialog {
    background-color: #14142b;
    border: 1px solid #2a2a5a;
    border-radius: 12px;
}
"""
