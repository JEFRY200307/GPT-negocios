"""
LlamaCppStrategy — Motor LLM 100% local usando llama-cpp-python.
Reemplaza Ollama: no necesita servidor externo ni internet.
Compatible con la interfaz ILLMStrategy.
"""
import os
import re
import logging
from typing import Callable, Iterator

from src.domain.interfaces.i_llm_strategy import ILLMStrategy

logger = logging.getLogger(__name__)


class LlamaCppStrategy(ILLMStrategy):
    """
    Estrategia LLM usando llama-cpp-python.
    - Carga el modelo GGUF directamente en memoria (lazy load al primer uso)
    - Soporta streaming token a token
    - GPU acceleration automática si CUDA está disponible
    - Sin Ollama, sin internet
    """

    def __init__(self, model_path: str, n_ctx: int = 4096, n_gpu_layers: int = -1):
        self._model_path   = model_path
        self._n_ctx        = n_ctx
        self._n_gpu_layers = n_gpu_layers
        self._llm          = None  # Lazy load

    @property
    def model_name(self) -> str:
        return "Qwen2.5-7B (local · offline)"

    def is_available(self) -> bool:
        available = os.path.isfile(self._model_path)
        if not available:
            logger.warning("Modelo GGUF no encontrado: %s", self._model_path)
        return available

    def _ensure_loaded(self):
        if self._llm is not None:
            return
        try:
            from llama_cpp import Llama
            logger.info("Cargando modelo LLM desde: %s", self._model_path)
            self._llm = Llama(
                model_path   = self._model_path,
                n_ctx        = self._n_ctx,
                n_gpu_layers = self._n_gpu_layers,
                n_threads    = max(1, (os.cpu_count() or 4) - 2),
                verbose      = False,
            )
            logger.info("Modelo cargado correctamente: %s", self.model_name)
        except Exception as e:
            logger.error("Error cargando modelo: %s", e)
            raise RuntimeError(f"No se pudo cargar el modelo GGUF: {e}") from e

    @staticmethod
    def _strip_thinking(text: str) -> str:
        """Elimina bloques <think>...</think> que Qwen3 puede emitir."""
        return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()

    def generate(self, prompt: str, context: str) -> str:
        self._ensure_loaded()
        full_prompt = f"{context}\n\n{prompt}" if context else prompt
        response = self._llm.create_chat_completion(
            messages    = [{"role": "user", "content": full_prompt}],
            max_tokens  = 2048,
            temperature = 0.7,
            stream      = False,
        )
        return self._strip_thinking(response["choices"][0]["message"]["content"])

    def stream(self, prompt: str, context: str) -> Iterator[str]:
        self._ensure_loaded()
        in_thinking = False
        full_prompt = f"{context}\n\n{prompt}" if context else prompt
        for chunk in self._llm.create_chat_completion(
            messages    = [{"role": "user", "content": full_prompt}],
            max_tokens  = 2048,
            temperature = 0.7,
            stream      = True,
        ):
            token = chunk["choices"][0]["delta"].get("content", "")
            if not token:
                continue
            if "<think>" in token:
                in_thinking = True
            if in_thinking:
                if "</think>" in token:
                    in_thinking = False
                continue
            yield token

    def chat_stream(self, messages: list[dict]) -> Iterator[str]:
        self._ensure_loaded()
        in_thinking = False
        for chunk in self._llm.create_chat_completion(
            messages    = messages,
            max_tokens  = 2048,
            temperature = 0.7,
            stream      = True,
        ):
            token = chunk["choices"][0]["delta"].get("content", "")
            if not token:
                continue
            if "<think>" in token:
                in_thinking = True
            if in_thinking:
                if "</think>" in token:
                    in_thinking = False
                continue
            yield token
