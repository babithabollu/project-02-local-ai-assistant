"""Measure per-prompt and aggregate performance metrics."""

import asyncio
import json
import os
import time
from pathlib import Path
from typing import List, Dict, Any

import numpy as np
import psutil

from src.config import settings
from src.inference.ollama_client import ollama_client
from src.models import BenchmarkResult


def _memory_mb() -> float:
    """Current process RSS in megabytes."""
    return psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024)


def _detect_quantization(model: str) -> str:
    """Infer quantization tag from model name string."""
    for tag in ("FP16", "Q8_0", "Q5_K_M", "Q4_K_M", "Q4_0"):
        if tag.lower() in model.lower():
            return tag
    return "Q4_K_M"  # Ollama default for most pulled models


async def benchmark_model(
    model: str,
    prompt_ids: List[int] | None = None,
) -> BenchmarkResult:
    """
    Run the full prompt suite against `model` and return aggregate metrics.

    prompt_ids: optional subset of prompt IDs; None = all prompts.
    """
    prompts_path = Path(settings.prompts_file)
    with prompts_path.open() as fh:
        all_prompts: List[Dict[str, Any]] = json.load(fh)

    if prompt_ids:
        prompts = [p for p in all_prompts if p["id"] in prompt_ids]
    else:
        prompts = all_prompts

    latencies: List[float] = []
    ttfts: List[float] = []
    tps_values: List[float] = []
    memory_deltas: List[float] = []
    peak_mem: float = 0.0

    t_suite_start = time.perf_counter()

    for entry in prompts:
        mem_before = _memory_mb()
        result = await ollama_client.generate(
            prompt=entry["prompt"],
            model=model,
            temperature=0.0,
            max_tokens=300,
        )
        mem_after = _memory_mb()

        latencies.append(result.total_latency_ms)
        ttfts.append(result.time_to_first_token_ms)
        if result.tokens_per_second > 0:
            tps_values.append(result.tokens_per_second)
        delta = mem_after - mem_before
        memory_deltas.append(delta)
        peak_mem = max(peak_mem, mem_after)

    t_suite_end = time.perf_counter()

    lat_arr = np.array(latencies)

    return BenchmarkResult(
        model=model,
        quantization=_detect_quantization(model),
        test_prompts_count=len(prompts),
        avg_tokens_per_second=float(np.mean(tps_values)) if tps_values else 0.0,
        p50_latency_ms=float(np.percentile(lat_arr, 50)),
        p95_latency_ms=float(np.percentile(lat_arr, 95)),
        p99_latency_ms=float(np.percentile(lat_arr, 99)),
        avg_time_to_first_token_ms=float(np.mean(ttfts)),
        peak_memory_mb=peak_mem,
        avg_memory_mb=float(np.mean(memory_deltas) + peak_mem),
        total_test_duration_seconds=t_suite_end - t_suite_start,
    )
