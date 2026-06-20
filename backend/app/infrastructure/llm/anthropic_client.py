"""
AnthropicClient — BaseLLMClient implementation for the Anthropic Messages API.

This is the original LLMClient, refactored to implement BaseLLMClient so it
can be swapped with GeminiClient (or any other provider) via configuration.
"""
import json

import httpx

from app.infrastructure.llm.base_llm_client import BaseLLMClient, LLMError


class AnthropicClient(BaseLLMClient):
    def __init__(
        self,
        api_key: str,
        model: str = "claude-sonnet-4-6",
        base_url: str = "https://api.anthropic.com/v1/messages",
        max_tokens: int = 1024,
        temperature: float = 0.3,
    ):
        super().__init__(api_key, model, max_tokens, temperature)
        self.base_url = base_url

    def complete(self, prompt: str, system: str = "") -> str:
        messages = [{"role": "user", "content": prompt}]
        return self.complete_with_history(messages, system=system)

    def complete_with_history(self, messages: list[dict], system: str = "") -> str:
        payload = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "messages": messages,
        }
        if system:
            payload["system"] = system

        with httpx.Client(timeout=60.0) as client:
            response = client.post(self.base_url, headers=self._build_headers(), json=payload)

        if response.status_code >= 400:
            self._handle_error(response)

        data = response.json()
        text_parts = [
            block.get("text", "")
            for block in data.get("content", [])
            if block.get("type") == "text"
        ]
        return "\n".join(text_parts).strip()

    def _build_headers(self) -> dict:
        return {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
        }

    def _handle_error(self, response: httpx.Response) -> None:
        try:
            detail = response.json()
        except json.JSONDecodeError:
            detail = response.text
        raise LLMError(f"Anthropic API error ({response.status_code}): {detail}")
