"""Interfaz Repository para el motor RAG (ChromaDB)."""
from abc import ABC, abstractmethod


class IRAGRepository(ABC):
    """Contrato para el repositorio de conocimiento vectorial."""

    @abstractmethod
    def query(self, query_text: str, n_results: int = 5) -> list[str]:
        """
        Recupera fragmentos relevantes de la base de conocimiento.

        Args:
            query_text: Consulta en lenguaje natural.
            n_results: Número de fragmentos a recuperar.

        Returns:
            Lista de strings con los fragmentos más relevantes.
        """
        pass

    @abstractmethod
    def index_document(self, path: str, metadata: dict | None = None) -> int:
        """
        Indexa un documento PDF en la base de datos vectorial.

        Args:
            path: Ruta al archivo PDF.
            metadata: Metadatos opcionales (título, autor, etc.).

        Returns:
            Número de fragmentos indexados.
        """
        pass

    @abstractmethod
    def get_collection_count(self) -> int:
        """Retorna el número de fragmentos en la colección activa."""
        pass
