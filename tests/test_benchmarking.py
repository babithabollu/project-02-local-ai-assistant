"""Tests for benchmark metric accuracy."""

import asyncio
import json
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock

import pytest

from src.benchmarking.performance import benchmark_model
from src.inference.ollama_client import OllamaResponse
from src.models import BenchmarkResult


def _fake_response(tps: float = 30.0, latency_ms: float = 500.0) -> OllamaResponse:
    return OllamaResponse(
        text="test response",
        model="llama3.2:3b",
        tokens_generated=50,
        time_to_first_token_ms=latency_ms * 0.2,
        total_latency_ms=latency_ms,
        tokens_per_second=tps,
    )


@pytest.mark.asyncio
async def test_benchmark_returns_result(tmp_path, monkeypatch):
    """benchmark_model returns a valid BenchmarkResult."""
    prompts = [
        {"id": 1, "type": "factual", "prompt": "What is 1+1?", "expected_length": "short"},
        {"id": 2, "type": "factual", "prompt": "What is 2+2?", "expected_length": "short"},
    ]
    prompts_file = tmp_path / "test_prompts.json"
    prompts_file.write_text(json.dumps(prompts))

    monkeypatch.setattr("src.benchmarking.performance.settings.prompts_file", str(prompts_file))

    with patch(
        "src.benchmarking.performance.ollama_client.generate",
        new=AsyncMock(return_value=_fake_response()),
    ):
        result = await benchmark_model("llama3.2:3b")

    assert isinstance(result, BenchmarkResult)
    assert result.test_prompts_count == 2
    assert result.avg_tokens_per_second == pytest.approx(30.0)
    assert result.p50_latency_ms > 0
    assert result.p95_latency_ms >= result.p50_latency_ms


@pytest.mark.asyncio
async def test_benchmark_subset(tmp_path, monkeypatch):
    """prompt_ids filter limits prompts tested."""
    prompts = [
        {"id": i, "type": "factual", "prompt": f"Q{i}", "expected_length": "short"}
        for i in range(1, 11)
    ]
    prompts_file = tmp_path / "test_prompts.json"
    prompts_file.write_text(json.dumps(prompts))

    monkeypatch.setattr("src.benchmarking.performance.settings.prompts_file", str(prompts_file))

    with patch(
        "src.benchmarking.performance.ollama_client.generate",
        new=AsyncMock(return_value=_fake_response()),
    ):
        result = await benchmark_model("llama3.2:3b", prompt_ids=[1, 2, 3])

    assert result.test_prompts_count == 3
