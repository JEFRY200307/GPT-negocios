"""
Osterwalder AI Engine v2.0 - Punto de entrada principal.
Soporta ejecución como script Python Y como .exe empaquetado por PyInstaller.
"""
import sys
import os

# --- PATCH PARA PYINSTALLER WINDOWED MODE ---
# PyInstaller con console=False asigna None a sys.stdout/stderr. 
# Transformers intenta leer sys.stdout.isatty() y crashea.
class DummyStream:
    def isatty(self): return False
    def write(self, data): pass
    def flush(self): pass

if sys.stdout is None: sys.stdout = DummyStream()
if sys.stderr is None: sys.stderr = DummyStream()
# ---------------------------------------------

import logging

# ── Configurar paths ANTES de cualquier import ─────────────────────────────

def _get_paths():
    """
    Detecta si corre como .exe (PyInstaller) o como script Python.
    Retorna (exe_dir, internal_dir):
      - exe_dir:      directorio junto al .exe  → escribible (engine/, logs)
      - internal_dir: recursos bundleados        → solo lectura (src/, estilos)
    """
    if getattr(sys, "frozen", False):
        # Corriendo como .exe empaquetado
        exe_dir      = os.path.dirname(sys.executable)
        internal_dir = sys._MEIPASS            # carpeta temporal con los recursos
    else:
        # Corriendo como script Python normal (desarrollo)
        exe_dir      = os.path.dirname(os.path.abspath(__file__))
        internal_dir = exe_dir

    return exe_dir, internal_dir

BASE_DIR, INTERNAL_DIR = _get_paths()
ENGINE_DIR = os.path.join(BASE_DIR, "engine")
MODEL_PATH = os.path.join(ENGINE_DIR, "models", "Qwen2.5-7B-Instruct-Q4_K_M.gguf")

# Exportar como variables de entorno para el resto del código
os.environ["OSTERWALDER_BASE_DIR"]     = BASE_DIR
os.environ["OSTERWALDER_ENGINE_DIR"]   = ENGINE_DIR
os.environ["OSTERWALDER_INTERNAL_DIR"] = INTERNAL_DIR

# Anclar HuggingFace al directorio interno empaquetado (sin acceso a internet para embeddings)
BULDED_ENGINE_DIR = os.path.join(INTERNAL_DIR, "engine")
EMBEDDINGS_DIR = os.path.join(BULDED_ENGINE_DIR, "models", "embeddings")
os.environ["SENTENCE_TRANSFORMERS_HOME"] = EMBEDDINGS_DIR
os.environ["HF_HOME"]                    = EMBEDDINGS_DIR
os.environ["TRANSFORMERS_OFFLINE"]       = "1"      # fuerza modo offline
os.environ["HF_DATASETS_OFFLINE"]        = "1"

# ── Logging ────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logging.getLogger("sentence_transformers").setLevel(logging.WARNING)
logging.getLogger("chromadb").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("huggingface_hub").setLevel(logging.WARNING)
logging.getLogger("llama_cpp").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


def main():
    from PySide6.QtWidgets import QApplication, QSplashScreen
    from PySide6.QtGui import QPixmap
    from PySide6.QtCore import Qt

    app = QApplication(sys.argv)
    app.setApplicationName("Osterwalder AI Engine")
    app.setApplicationVersion("2.0.0")
    app.setOrganizationName("UNIVIRTUAL")

    # Cargar tema Qt
    qss_path = os.path.join(INTERNAL_DIR, "src", "presentation", "styles", "theme.qss")
    if os.path.exists(qss_path):
        with open(qss_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())

    # ── PASO 1: Verificar modelo GGUF ─────────────────────────────────────
    # Si no existe → mostrar diálogo de instalación ANTES de continuar
    if not os.path.isfile(MODEL_PATH):
        logger.info("Modelo GGUF no encontrado. Abriendo diálogo de instalación...")
        from src.presentation.widgets.setup_dialog import SetupDialog
        setup = SetupDialog(model_path=MODEL_PATH)
        result = setup.exec()   # BLOQUEA hasta que el usuario instale o salga

        from PySide6.QtWidgets import QDialog
        if result != QDialog.DialogCode.Accepted:
            logger.info("Usuario canceló la instalación. Saliendo.")
            sys.exit(0)

    # ── PASO 2: Mostrar splash screen ─────────────────────────────────────
    splash_pix = QPixmap(400, 250)
    splash_pix.fill(Qt.GlobalColor.black)
    splash = QSplashScreen(splash_pix)
    splash.showMessage(
        "Cargando Osterwalder AI Engine v2.0...",
        Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter,
        Qt.GlobalColor.white,
    )
    splash.show()
    app.processEvents()

    # ── PASO 3: Inicializar infraestructura ───────────────────────────────
    from src.infrastructure.llm.llamacpp_strategy import LlamaCppStrategy
    from src.infrastructure.rag.chroma_repository import ChromaRepository
    from src.presentation.state_manager import StateManager
    from src.presentation.main_window import MainWindow

    logger.info("Inicializando motor LLM offline: %s", MODEL_PATH)
    llm_strategy = LlamaCppStrategy(model_path=MODEL_PATH)

    logger.info("Inicializando base de conocimiento RAG...")
    rag_repo = ChromaRepository(
        persist_directory=os.path.join(BULDED_ENGINE_DIR, "vector_db")
    )

    state_manager = StateManager(
        llm_strategy=llm_strategy,
        rag_repository=rag_repo,
    )

    # ── PASO 4: Lanzar ventana principal ──────────────────────────────────
    window = MainWindow(state_manager=state_manager)
    window.show()
    splash.finish(window)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
