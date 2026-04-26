"""
SetupDialog — Pantalla de primer arranque.
Bloquea la app hasta que el modelo GGUF esté instalado.
El usuario solo hace clic en "Instalar" y espera.
"""
import os
import time
import logging
import requests
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QProgressBar, QFrame, QSizePolicy, QApplication,
)
from PySide6.QtCore import Qt, Signal, QRunnable, QObject, QThreadPool, Slot, QTimer
from PySide6.QtGui import QCloseEvent

logger = logging.getLogger(__name__)

# ── Configuración del modelo ────────────────────────────────────────────────
MODEL_REPO   = "bartowski/Qwen2.5-7B-Instruct-GGUF"
MODEL_FILE   = "Qwen2.5-7B-Instruct-Q4_K_M.gguf"
MODEL_SIZE_GB = 4.6
DOWNLOAD_URL = f"https://huggingface.co/{MODEL_REPO}/resolve/main/{MODEL_FILE}"


# ── Worker de descarga ──────────────────────────────────────────────────────

class _DownloadWorker(QRunnable):
    class Signals(QObject):
        progress  = Signal(int, int, float)  # (descargado_bytes, total_bytes, velocidad_MB/s)
        finished  = Signal()
        error     = Signal(str)

    def __init__(self, url: str, dest_path: str):
        super().__init__()
        self.url       = url
        self.dest_path = dest_path
        self.signals   = self.Signals()
        self._cancelled = False

    def cancel(self):
        self._cancelled = True

    @Slot()
    def run(self):
        tmp_path = self.dest_path + ".tmp"
        try:
            logger.info("⬇️  Iniciando descarga: %s", self.url)
            resp = requests.get(self.url, stream=True, timeout=30)
            resp.raise_for_status()

            total = int(resp.headers.get("content-length", 0))
            downloaded = 0
            chunk_size = 1024 * 1024  # 1 MB
            start_time = time.time()

            os.makedirs(os.path.dirname(self.dest_path), exist_ok=True)

            with open(tmp_path, "wb") as f:
                for chunk in resp.iter_content(chunk_size=chunk_size):
                    if self._cancelled:
                        return
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        elapsed = time.time() - start_time
                        speed = (downloaded / elapsed / 1024 / 1024) if elapsed > 0 else 0
                        self.signals.progress.emit(downloaded, total, speed)

            os.replace(tmp_path, self.dest_path)
            logger.info("✅ Modelo descargado: %s", self.dest_path)
            self.signals.finished.emit()

        except Exception as e:
            # Limpiar archivo temporal si falla
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except Exception:
                    pass
            logger.error("❌ Error descargando modelo: %s", e)
            self.signals.error.emit(str(e))


# ── Diálogo de configuración ────────────────────────────────────────────────

class SetupDialog(QDialog):
    """
    Diálogo modal de primer arranque.
    No se puede cerrar sin instalar el modelo — la app no funciona sin él.
    """

    def __init__(self, model_path: str, parent=None):
        super().__init__(parent)
        self._model_path   = model_path
        self._worker       = None
        self._downloading  = False
        self._completed    = False

        self.setWindowTitle("Osterwalder AI — Configuración inicial")
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowTitleHint |
            Qt.WindowType.CustomizeWindowHint
            # Sin botón de cerrar — el usuario DEBE instalar
        )
        self.setFixedSize(560, 480)
        self.setStyleSheet("""
            QDialog {
                background: #0d0d1f;
            }
            QLabel {
                background: transparent;
                color: #e0e0ff;
            }
        """)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Header decorativo ───────────────────────────────────────────
        header = QFrame()
        header.setFixedHeight(140)
        header.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1a0a3e, stop:0.5 #0d1a3e, stop:1 #0a0a1f);
                border-bottom: 1px solid #2a2a5a;
            }
        """)
        h_layout = QVBoxLayout(header)
        h_layout.setContentsMargins(32, 20, 32, 20)
        h_layout.setSpacing(6)

        icon_lbl = QLabel("🤖")
        icon_lbl.setStyleSheet("font-size: 40px;")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_lbl = QLabel("Osterwalder AI Engine")
        title_lbl.setStyleSheet(
            "font-size: 22px; font-weight: 800; color: #ffffff; letter-spacing: 0.5px;"
        )
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle_lbl = QLabel("Configuración inicial requerida")
        subtitle_lbl.setStyleSheet("font-size: 12px; color: #8888aa;")
        subtitle_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        h_layout.addWidget(icon_lbl)
        h_layout.addWidget(title_lbl)
        h_layout.addWidget(subtitle_lbl)
        root.addWidget(header)

        # ── Cuerpo ──────────────────────────────────────────────────────
        body = QFrame()
        body.setStyleSheet("QFrame { background: #0d0d1f; }")
        b_layout = QVBoxLayout(body)
        b_layout.setContentsMargins(40, 30, 40, 30)
        b_layout.setSpacing(16)

        # Info card
        info_card = QFrame()
        info_card.setStyleSheet("""
            QFrame {
                background: #111130;
                border: 1px solid #2a2a5a;
                border-radius: 12px;
            }
        """)
        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(20, 16, 20, 16)
        info_layout.setSpacing(10)

        QLabel("El asistente necesita el modelo de IA para funcionar.", info_card).setStyleSheet(
            "font-size: 13px; color: #ccccee; font-weight: 600;"
        )
        info_layout.addWidget(
            self._make_info_row("🔒", "Funciona 100% offline después de la instalación")
        )
        info_layout.addWidget(
            self._make_info_row("💾", f"Tamaño: ~{MODEL_SIZE_GB} GB  ·  Modelo: {MODEL_FILE}")
        )
        info_layout.addWidget(
            self._make_info_row("⚡", "Se instala una sola vez y no se vuelve a descargar")
        )
        b_layout.addWidget(info_card)

        # Estado actual
        self._status_lbl = QLabel("Haz clic en Instalar para comenzar la descarga.")
        self._status_lbl.setStyleSheet("font-size: 12px; color: #888899;")
        self._status_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status_lbl.setWordWrap(True)
        b_layout.addWidget(self._status_lbl)

        # Barra de progreso
        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setValue(0)
        self._progress.setFixedHeight(10)
        self._progress.setTextVisible(False)
        self._progress.setVisible(False)
        self._progress.setStyleSheet("""
            QProgressBar {
                background: #1e1e45;
                border-radius: 5px;
                border: none;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6c63ff, stop:1 #00d4ff);
                border-radius: 5px;
            }
        """)
        b_layout.addWidget(self._progress)

        # Stats de descarga
        self._stats_lbl = QLabel("")
        self._stats_lbl.setStyleSheet("font-size: 11px; color: #6c63ff;")
        self._stats_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._stats_lbl.setVisible(False)
        b_layout.addWidget(self._stats_lbl)

        b_layout.addStretch()

        # Botón principal
        self._install_btn = QPushButton("⬇️   Instalar modelo de IA")
        self._install_btn.setFixedHeight(52)
        self._install_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._install_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #6c63ff, stop:1 #4f46e5);
                border-radius: 12px;
                color: white;
                font-size: 15px;
                font-weight: 700;
                letter-spacing: 0.5px;
            }
            QPushButton:hover { background: #7c73ff; }
            QPushButton:disabled {
                background: #2a2a5a;
                color: #555577;
            }
        """)
        self._install_btn.clicked.connect(self._start_download)
        b_layout.addWidget(self._install_btn)

        root.addWidget(body, stretch=1)

    def _make_info_row(self, emoji: str, text: str) -> QLabel:
        lbl = QLabel(f"{emoji}  {text}")
        lbl.setStyleSheet("font-size: 12px; color: #888899;")
        return lbl

    # ── Lógica de descarga ──────────────────────────────────────────────

    def _start_download(self):
        if self._downloading:
            return
        self._downloading = True
        self._install_btn.setEnabled(False)
        self._install_btn.setText("⏳   Descargando...")
        self._progress.setVisible(True)
        self._stats_lbl.setVisible(True)
        self._status_lbl.setText("Descargando el modelo... No cierres la ventana.")

        self._worker = _DownloadWorker(DOWNLOAD_URL, self._model_path)
        self._worker.signals.progress.connect(self._on_progress)
        self._worker.signals.finished.connect(self._on_finished)
        self._worker.signals.error.connect(self._on_error)
        QThreadPool.globalInstance().start(self._worker)

    @Slot(int, int, float)
    def _on_progress(self, downloaded: int, total: int, speed: float):
        if total > 0:
            pct = int(downloaded * 100 / total)
            self._progress.setValue(pct)
            downloaded_gb = downloaded / 1024 / 1024 / 1024
            total_gb = total / 1024 / 1024 / 1024
            eta_s = ((total - downloaded) / (speed * 1024 * 1024)) if speed > 0 else 0
            eta = f"{int(eta_s // 60)}m {int(eta_s % 60)}s" if eta_s < 3600 else "—"
            self._stats_lbl.setText(
                f"{pct}%  ·  {downloaded_gb:.2f} / {total_gb:.2f} GB  ·  "
                f"{speed:.1f} MB/s  ·  Est. {eta}"
            )

    @Slot()
    def _on_finished(self):
        self._completed = True
        self._downloading = False
        self._progress.setValue(100)
        self._install_btn.setText("✅   Modelo instalado")
        self._status_lbl.setText("✅ ¡Instalación completada! Iniciando la aplicación...")
        self._status_lbl.setStyleSheet("font-size: 12px; color: #4ade80; font-weight: 600;")
        self._stats_lbl.setVisible(False)
        # Auto-cerrar tras 1.5s y continuar a la app
        QTimer.singleShot(1500, self.accept)

    @Slot(str)
    def _on_error(self, error_msg: str):
        self._downloading = False
        self._install_btn.setEnabled(True)
        self._install_btn.setText("🔄   Reintentar descarga")
        self._progress.setValue(0)
        self._status_lbl.setText(
            f"❌ Error: {error_msg[:80]}\n\nVerifica tu conexión a internet e intenta de nuevo."
        )
        self._status_lbl.setStyleSheet("font-size: 12px; color: #f87171;")
        self._stats_lbl.setVisible(False)

    # ── Bloquear cierre hasta que esté listo ───────────────────────────

    def closeEvent(self, event: QCloseEvent):
        if self._completed:
            event.accept()
        else:
            # Cancelar descarga en curso y salir de la app
            from PySide6.QtWidgets import QMessageBox
            reply = QMessageBox.question(
                self,
                "¿Salir?",
                "El modelo aún no está instalado.\n\n"
                "La aplicación no puede funcionar sin él.\n"
                "¿Deseas salir?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.Yes:
                if self._worker:
                    self._worker.cancel()
                event.accept()
                QApplication.quit()
            else:
                event.ignore()
