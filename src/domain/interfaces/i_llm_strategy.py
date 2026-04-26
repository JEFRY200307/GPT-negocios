"""Interfaz Strategy para el motor de lenguaje (LLM)."""
from abc import ABC, abstractmethod
from typing import Iterator


class ILLMStrategy(ABC):
    """
    Contrato para cualquier motor de lenguaje natural.

    Implementaciones:
        - OllamaStrategy  → Desarrollo local (requiere Ollama corriendo)
        - LlamaCppStrategy → Producción (.exe, sin internet)
    """

    @abstractmethod
    def generate(self, prompt: str, context: str) -> str:
        """
        Genera una respuesta completa dado un prompt y contexto RAG.

        Args:
            prompt: Instrucción del usuario enriquecida con template.
            context: Fragmentos recuperados de la base de datos vectorial.

        Returns:
            Respuesta completa del modelo como string.
        """
        pass

    @abstractmethod
    def stream(self, prompt: str, context: str) -> Iterator[str]:
        """
        Genera tokens de forma streaming para actualizar la UI en tiempo real.

        Args:
            prompt: Instrucción del usuario enriquecida con template.
            context: Fragmentos recuperados de la base de datos vectorial.

        Yields:
            Tokens o fragmentos de texto a medida que se generan.
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """
        Verifica si el backend LLM está disponible y listo para usar.

        Returns:
            True si el LLM puede responder, False en caso contrario.
        """
        pass

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Nombre del modelo actualmente cargado."""
        pass
