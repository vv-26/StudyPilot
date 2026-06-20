"""
GeminiClient — BaseLLMClient implementation for Google's Gemini API
(e.g. gemini-1.5-flash) via the generateContent REST endpoint.
"""
import json

import httpx

from app.infrastructure.llm.base_llm_client import BaseLLMClient, LLMError


class GeminiClient(BaseLLMClient):
    def __init__(
        self,
        api_key: str,
        model: str = "gemini-1.5-flash",
        base_url: str = "https://generativelanguage.googleapis.com/v1beta",
        max_tokens: int = 1024,
        temperature: float = 0.3,
    ):
        super().__init__(api_key, model, max_tokens, temperature)
        self.base_url = base_url

    def complete(self, prompt: str, system: str = "") -> str:
        messages = [{"role": "user", "content": prompt}]
        return self.complete_with_history(messages, system=system)

    def complete_with_history(self, messages: list[dict], system: str = "") -> str:
        payload = self._build_payload(messages, system)
        url = f"{self.base_url}/models/{self.model}:generateContent"

        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                url,
                headers=self._build_headers(),
                params={"key": self.api_key},
                json=payload,
            )

        if response.status_code >= 400:
            self._handle_error(response)

        data = response.json()
        return self._extract_text(data)

    def _build_payload(self, messages: list[dict], system: str) -> dict:
        # Gemini uses "model" instead of "assistant" for prior model turns.
        contents = [
            {
                "role": "model" if m["role"] == "assistant" else "user",
                "parts": [{"text": m["content"]}],
            }
            for m in messages
        ]

        payload = {
            "contents": contents,
            "generationConfig": {
                "maxOutputTokens": self.max_tokens,
                "temperature": self.temperature,
            },
        }

        if system:
            payload["systemInstruction"] = {"parts": [{"text": system}]}

        return payload

    def _extract_text(self, data: dict) -> str:
        candidates = data.get("candidates", [])
        if not candidates:
            return ""
        parts = candidates[0].get("content", {}).get("parts", [])
        return "\n".join(p.get("text", "") for p in parts).strip()

    def _build_headers(self) -> dict:
        return {"Content-Type": "application/json"}

    def _handle_error(self, response: httpx.Response) -> None:
        try:
            detail = response.json()
        except json.JSONDecodeError:
            detail = response.text
        raise LLMError(f"Gemini API error ({response.status_code}): {detail}")
