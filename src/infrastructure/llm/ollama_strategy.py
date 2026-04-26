"""
Strategy: OllamaStrategy — LLM via Ollama REST API (modo Desarrollo).
Requiere: ollama serve corriendo + qwen3:8b descargado.
"""
import logging
from typing import Iterator

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

from src.domain.interfaces.i_llm_strategy import ILLMStrategy

logger = logging.getLogger(__name__)

OLLAMA_MODEL = "qwen3:8b"


class OllamaStrategy(ILLMStrategy):
    def __init__(self, model: str = OLLAMA_MODEL, host: str = "http://localhost:11434"):
        self._model = model
        self._host = host
        self._client = None
        if OLLAMA_AVAILABLE:
            self._client = ollama.Client(host=host)

    @property
    def model_name(self) -> str:
        return self._model

    def is_available(self) -> bool:
        if not OLLAMA_AVAILABLE or self._client is None:
            return False
        try:
            models = self._client.list()
            available = [m.model for m in models.models]
            return any(self._model in m for m in available)
        except Exception as e:
            logger.warning("Ollama no disponible: %s", e)
            return False

    def generate(self, prompt: str, context: str) -> str:
        if not OLLAMA_AVAILABLE:
            raise RuntimeError("Instala 'ollama' con: pip install ollama")
        try:
            response = self._client.generate(
                model=self._model, prompt=prompt,
                options={"temperature": 0.3, "top_p": 0.9},
            )
            return response.response
        except Exception as e:
            logger.error("Error en OllamaStrategy.generate: %s", e)
            raise RuntimeError(f"Error al generar con Ollama: {e}")

    def stream(self, prompt: str, context: str) -> Iterator[str]:
        if not OLLAMA_AVAILABLE:
            raise RuntimeError("Instala 'ollama' con: pip install ollama")
        try:
            for chunk in self._client.generate(
                model=self._model, prompt=prompt, stream=True,
                options={"temperature": 0.3},
            ):
                if chunk.response:
                    yield chunk.response
        except Exception as e:
            logger.error("Error en OllamaStrategy.stream: %s", e)
            raise RuntimeError(f"Error en streaming con Ollama: {e}")

    def chat_stream(self, messages: list[dict]) -> Iterator[str]:
        """
        Streaming de chat con historial completo de conversación.
        messages: [{"role": "system"|"user"|"assistant", "content": str}, ...]
        """
        if not OLLAMA_AVAILABLE:
            raise RuntimeError("Instala 'ollama' con: pip install ollama")
        try:
            for chunk in self._client.chat(
                model=self._model,
                messages=messages,
                stream=True,
                options={"temperature": 0.7, "top_p": 0.9},
            ):
                token = chunk.message.content
                if token:
                    yield token
        except Exception as e:
            logger.error("Error en OllamaStrategy.chat_stream: %s", e)
            raise RuntimeError(f"Error en chat streaming: {e}")
