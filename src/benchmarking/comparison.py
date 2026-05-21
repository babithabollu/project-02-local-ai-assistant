"""Run the same prompt suite across multiple models and persist results."""

import asyncio
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List

from src.benchmarking.performance import benchmark_model
from src.config import settings
from src.models import BenchmarkResult


async def run_comparison(
    models: List[str] | None = None,
) -> List[BenchmarkResult]:
    """
    Benchmark each model sequentially (Ollama can only run one at a time).

    Returns list of BenchmarkResult, one per model.
    """
    if models is None:
        models = settings.comparison_models

    results: List[BenchmarkResult] = []
    results_dir = Path(settings.results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)

    for model in models:
        print(f"Benchmarking {model} …")
        result = await benchmark_model(model)
        results.append(result)

        # Persist raw result
        date_str = datetime.now().strftime("%Y%m%d")
        safe_name = model.replace(":", "_").replace("/", "_")
        out_path = results_dir / f"{safe_name}_{date_str}.json"
        out_path.write_text(result.model_dump_json(indent=2))
        print(f"  Saved → {out_path}")

    return results
