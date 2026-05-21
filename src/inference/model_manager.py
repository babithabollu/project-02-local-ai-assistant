"""Track and switch the active Ollama model."""

from typing import List, Optional
from src.config import settings
from src.inference.ollama_client import ollama_client


class ModelManager:
    """Manage which model is currently active."""

    def __init__(self) -> None:
        self._active: str = settings.default_model

    @property
    def active_model(self) -> str:
        return self._active

    async def switch(self, model: str) -> str:
        """Switch active model; validates it exists locally first."""
        available = await self.list_available()
        names = [m["name"] for m in available]
        if model not in names:
            raise ValueError(
                f"Model '{model}' not found locally. Available: {names}"
            )
        self._active = model
        return self._active

    async def list_available(self) -> List[dict]:
        """Return models available in Ollama."""
        return await ollama_client.list_models()

    async def ensure_model(self, model: str) -> None:
        """Pull model if not already present locally."""
        available = [m["name"] for m in await self.list_available()]
        if model not in available:
            await ollama_client.pull_model(model)


model_manager = ModelManager()
