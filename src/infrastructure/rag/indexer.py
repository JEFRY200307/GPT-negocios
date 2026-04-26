"""
Script de indexación: Procesa PDFs y los carga en la base de datos vectorial.
Ejecutar una vez antes de empaquetar con PyInstaller.

Uso:
    python src/infrastructure/rag/indexer.py --source ./docs/knowledge/
"""
import argparse
import logging
import os
import sys

# Agregar el root al path para imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from src.infrastructure.rag.chroma_repository import ChromaRepository

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description="Indexa PDFs en la base de datos vectorial ChromaDB."
    )
    parser.add_argument(
        "--source",
        required=True,
        help="Carpeta con los PDFs a indexar (libros, tesis, etc.)",
    )
    parser.add_argument(
        "--db",
        default="./engine/vector_db",
        help="Ruta a la base de datos vectorial (default: ./engine/vector_db)",
    )
    args = parser.parse_args()

    source_dir = os.path.abspath(args.source)
    db_dir = os.path.abspath(args.db)

    if not os.path.isdir(source_dir):
        logger.error("El directorio fuente no existe: %s", source_dir)
        sys.exit(1)

    os.makedirs(db_dir, exist_ok=True)
    logger.info("Base de datos vectorial: %s", db_dir)

    repo = ChromaRepository(persist_directory=db_dir)

    pdf_files = [
        os.path.join(root, f)
        for root, _, files in os.walk(source_dir)
        for f in files
        if f.lower().endswith(".pdf")
    ]

    if not pdf_files:
        logger.warning("No se encontraron PDFs en: %s", source_dir)
        sys.exit(0)

    logger.info("Encontrados %d PDFs para indexar.", len(pdf_files))
    total_chunks = 0

    for pdf_path in pdf_files:
        logger.info("Procesando: %s", os.path.basename(pdf_path))
        try:
            chunks = repo.index_document(
                path=pdf_path,
                metadata={"source": os.path.basename(pdf_path), "type": "knowledge_base"},
            )
            total_chunks += chunks
        except Exception as e:
            logger.error("Error procesando '%s': %s. Continuando...", pdf_path, e)

    logger.info(
        "✅ Indexación completa: %d fragmentos en %d documentos.",
        total_chunks,
        len(pdf_files),
    )
    logger.info("Base de datos lista en: %s", db_dir)


if __name__ == "__main__":
    main()
