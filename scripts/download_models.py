"""
Script para pre-descargar el modelo de embeddings antes del build.
Los modelos se guardan en engine/models/ para que el .exe los use
sin necesitar internet.
"""
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(PROJECT_ROOT, "engine", "models", "embeddings")

def download_embedding_model():
    os.makedirs(MODELS_DIR, exist_ok=True)
    
    # Decirle a HuggingFace/SentenceTransformers dónde guardar
    os.environ["SENTENCE_TRANSFORMERS_HOME"] = MODELS_DIR
    os.environ["HF_HOME"] = MODELS_DIR
    
    print(f"[INFO] Descargando modelo a: {MODELS_DIR}")
    
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer("all-MiniLM-L6-v2", cache_folder=MODELS_DIR)
        # Test rápido
        test = model.encode(["test"])
        print(f"[OK] Modelo descargado correctamente. Embedding shape: {test.shape}")
        return True
    except Exception as e:
        print(f"[ERROR] No se pudo descargar el modelo: {e}")
        return False

if __name__ == "__main__":
    success = download_embedding_model()
    sys.exit(0 if success else 1)
