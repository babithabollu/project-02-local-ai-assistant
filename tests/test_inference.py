"""Tests for the Ollama client wrapper."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from src.inference.ollama_client import OllamaClient, OllamaResponse


@pytest.mark.asyncio
async def test_generate_returns_response():
    """generate() returns OllamaResponse with correct fields."""
    mock_data = {
        "response": "42",
        "model": "llama3.2:3b",
        "eval_count": 5,
        "eval_duration": 500_000_000,   # 0.5 s in ns
        "prompt_eval_duration": 100_000_000,
    }

    client = OllamaClient()

    async def fake_post(*args, **kwargs):
        resp = MagicMock()
        resp.raise_for_status = MagicMock()
        resp.json = MagicMock(return_value=mock_data)
        return resp

    with patch.object(client._client, "post", new=AsyncMock(side_effect=fake_post)):
        result = await client.generate("What is 6×7?", model="llama3.2:3b")

    assert isinstance(result, OllamaResponse)
    assert result.text == "42"
    assert result.model == "llama3.2:3b"
    assert result.tokens_generated == 5
    assert result.tokens_per_second == pytest.approx(10.0, rel=0.01)


@pytest.mark.asyncio
async def test_list_models_returns_list():
    """list_models() returns the models array from Ollama."""
    mock_resp = {"models": [{"name": "llama3.2:3b"}, {"name": "phi3:mini"}]}
    client = OllamaClient()

    async def fake_get(*args, **kwargs):
        resp = MagicMock()
        resp.raise_for_status = MagicMock()
        resp.json = MagicMock(return_value=mock_resp)
        return resp

    with patch.object(client._client, "get", new=AsyncMock(side_effect=fake_get)):
        models = await client.list_models()

    assert len(models) == 2
    assert models[0]["name"] == "llama3.2:3b"


@pytest.mark.asyncio
async def test_generate_zero_tps_when_no_eval():
    """tokens_per_second is 0 when Ollama returns zero eval_duration."""
    mock_data = {
        "response": "hi",
        "model": "phi3:mini",
        "eval_count": 0,
        "eval_duration": 0,
        "prompt_eval_duration": 0,
    }
    client = OllamaClient()

    async def fake_post(*args, **kwargs):
        resp = MagicMock()
        resp.raise_for_status = MagicMock()
        resp.json = MagicMock(return_value=mock_data)
        return resp

    with patch.object(client._client, "post", new=AsyncMock(side_effect=fake_post)):
        result = await client.generate("ping")

    assert result.tokens_per_second == 0.0
