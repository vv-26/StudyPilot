"""
BaseLLMClient — abstract base for all LLM client implementations.

This follows the same Strategy pattern used for ITextExtractor/IClassifier:
RAGService depends on this abstraction rather than a concrete provider,
so swapping LLM providers (Anthropic, Gemini, OpenAI, etc.) requires no
changes to RAGService.
"""
from abc import ABC, abstractmethod


class LLMError(Exception):
    """Raised when the LLM API returns an error response."""


class BaseLLMClient(ABC):
    def __init__(self, api_key: str, model: str, max_tokens: int = 1024, temperature: float = 0.3):
        self.api_key = api_key
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature

    @abstractmethod
    def complete(self, prompt: str, system: str = "") -> str:
        """Send a single-turn prompt (with optional system instruction) and
        return the generated text."""
        raise NotImplementedError

    @abstractmethod
    def complete_with_history(self, messages: list[dict], system: str = "") -> str:
        """Send a multi-turn conversation and return the generated text.

        `messages` is a list of {"role": "user"|"assistant", "content": str}
        dicts, in chronological order.
        """
        raise NotImplementedError

    @abstractmethod
    def _build_headers(self) -> dict:
        """Build provider-specific request headers."""
        raise NotImplementedError

    @abstractmethod
    def _handle_error(self, response) -> None:
        """Inspect an error response and raise LLMError with details."""
        raise NotImplementedError
