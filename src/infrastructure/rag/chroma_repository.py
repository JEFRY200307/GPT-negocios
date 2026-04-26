"""Implementación ChromaDB del repositorio RAG."""
import logging
import os
from typing import Optional

from src.domain.interfaces.i_rag_repository import IRAGRepository

logger = logging.getLogger(__name__)

COLLECTION_NAME = "osterwalder_knowledge"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


class ChromaRepository(IRAGRepository):
    """
    Repositorio de conocimiento vectorial basado en ChromaDB.
    Indexa PDFs de libros UNIVIRTUAL y la tesis para enriquecer el contexto RAG.
    """

    def __init__(self, persist_directory: str):
        self._persist_dir = persist_directory
        self._client = None
        self._collection = None
        self._embedder = None
        self._initialize()

    def _initialize(self) -> None:
        """Inicializa ChromaDB y el modelo de embeddings."""
        try:
            import chromadb
            from sentence_transformers import SentenceTransformer

            logger.info("Inicializando ChromaDB en: %s", self._persist_dir)
            self._client = chromadb.PersistentClient(path=self._persist_dir)
            self._collection = self._client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )

            logger.info("Cargando modelo de embeddings: %s", EMBEDDING_MODEL)
            self._embedder = SentenceTransformer(EMBEDDING_MODEL)

            count = self._collection.count()
            logger.info("Colección '%s': %d fragmentos indexados.", COLLECTION_NAME, count)

        except ImportError as e:
            logger.error("Dependencia faltante: %s. Instala con: pip install chromadb sentence-transformers", e)
            raise
        except Exception as e:
            logger.error("Error inicializando ChromaDB: %s", e)
            raise

    def query(self, query_text: str, n_results: int = 5) -> list[str]:
        """Recupera los fragmentos más relevantes para la consulta."""
        if not self._collection or self._collection.count() == 0:
            logger.warning("Base de conocimiento vacía. Ejecuta el indexador primero.")
            return []

        try:
            query_embedding = self._embedder.encode([query_text]).tolist()
            results = self._collection.query(
                query_embeddings=query_embedding,
                n_results=min(n_results, self._collection.count()),
            )
            documents = results.get("documents", [[]])[0]
            logger.debug("RAG Query: '%s' → %d fragmentos recuperados.", query_text[:50], len(documents))
            return documents
        except Exception as e:
            logger.error("Error en RAG query: %s", e)
            return []

    def index_document(self, path: str, metadata: Optional[dict] = None) -> int:
        """Indexa un documento PDF en ChromaDB."""
        try:
            import pypdf

            if not os.path.exists(path):
                raise FileNotFoundError(f"Archivo no encontrado: {path}")

            chunks = self._extract_chunks(path)
            if not chunks:
                logger.warning("No se extrajeron fragmentos de: %s", path)
                return 0

            meta = metadata or {"source": os.path.basename(path)}
            embeddings = self._embedder.encode(chunks).tolist()

            ids = [f"{os.path.basename(path)}_{i}" for i in range(len(chunks))]
            self._collection.add(
                ids=ids,
                documents=chunks,
                embeddings=embeddings,
                metadatas=[meta] * len(chunks),
            )

            logger.info("Indexados %d fragmentos de: %s", len(chunks), path)
            return len(chunks)

        except Exception as e:
            logger.error("Error indexando '%s': %s", path, e)
            raise

    def _extract_chunks(self, pdf_path: str) -> list[str]:
        """Extrae texto del PDF y lo divide en chunks con overlap."""
        import pypdf

        text = ""
        with open(pdf_path, "rb") as f:
            reader = pypdf.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"

        # Dividir en chunks con overlap
        chunks = []
        start = 0
        while start < len(text):
            end = start + CHUNK_SIZE
            chunks.append(text[start:end].strip())
            start += CHUNK_SIZE - CHUNK_OVERLAP

        return [c for c in chunks if len(c) > 50]  # Filtrar chunks muy cortos

    def get_collection_count(self) -> int:
        """Retorna el número de fragmentos en la colección."""
        return self._collection.count() if self._collection else 0
