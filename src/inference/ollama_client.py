"""Async wrapper around the Ollama HTTP API."""

import time
import httpx
from typing import Any, Dict, List, Optional

from src.config import settings


class OllamaResponse:
    """Container for a raw Ollama inference result."""

    def __init__(
        self,
        text: str,
        model: str,
        tokens_generated: int,
        time_to_first_token_ms: float,
        total_latency_ms: float,
        tokens_per_second: float,
    ) -> None:
        self.text = text
        self.model = model
        self.tokens_generated = tokens_generated
        self.time_to_first_token_ms = time_to_first_token_ms
        self.total_latency_ms = total_latency_ms
        self.tokens_per_second = tokens_per_second


class OllamaClient:
    """Thin wrapper around the Ollama REST API."""

    def __init__(self, host: str = settings.ollama_host) -> None:
        self.host = host.rstrip("/")
        self._client = httpx.AsyncClient(timeout=settings.request_timeout_seconds)

    async def generate(
        self,
        prompt: str,
        model: str = settings.default_model,
        temperature: float = 0.0,
        max_tokens: int = 300,
    ) -> OllamaResponse:
        """Send a prompt and return structured metrics."""
        payload: Dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        t_start = time.perf_counter()
        resp = await self._client.post(f"{self.host}/api/generate", json=payload)
        resp.raise_for_status()
        t_end = time.perf_counter()

        data = resp.json()
        total_ms = (t_end - t_start) * 1000.0

        # Ollama reports eval_duration in nanoseconds
        eval_ns: int = data.get("eval_duration", 0)
        prompt_ns: int = data.get("prompt_eval_duration", 0)
        eval_count: int = data.get("eval_count", 0)

        ttft_ms = (prompt_ns / 1e6) if prompt_ns else total_ms * 0.2
        tps = (eval_count / (eval_ns / 1e9)) if eval_ns and eval_count else 0.0

        return OllamaResponse(
            text=data.get("response", ""),
            model=data.get("model", model),
            tokens_generated=eval_count,
            time_to_first_token_ms=ttft_ms,
            total_latency_ms=total_ms,
            tokens_per_second=tps,
        )

    async def list_models(self) -> List[Dict[str, Any]]:
        """Return list of locally available models."""
        resp = await self._client.get(f"{self.host}/api/tags")
        resp.raise_for_status()
        return resp.json().get("models", [])

    async def pull_model(self, name: str) -> None:
        """Stream-pull a model (blocks until complete)."""
        async with self._client.stream(
            "POST", f"{self.host}/api/pull", json={"name": name}
        ) as resp:
            resp.raise_for_status()
            async for _ in resp.aiter_lines():
                pass  # consume stream; progress logged server-side

    async def delete_model(self, name: str) -> None:
        """Remove a model from local disk."""
        resp = await self._client.delete(f"{self.host}/api/delete", json={"name": name})
        resp.raise_for_status()

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.aclose()


# Module-level singleton reused by FastAPI app
ollama_client = OllamaClient()
