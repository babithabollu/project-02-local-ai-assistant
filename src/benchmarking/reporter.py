"""Generate markdown and PNG comparison reports from benchmark results."""

from datetime import datetime
from pathlib import Path
from typing import List

import matplotlib
matplotlib.use("Agg")  # headless backend
import matplotlib.pyplot as plt
import numpy as np

from src.config import settings
from src.models import BenchmarkResult


def _bar_chart(
    labels: List[str],
    values: List[float],
    title: str,
    ylabel: str,
    out_path: Path,
) -> None:
    """Render a simple bar chart and save to PNG."""
    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.arange(len(labels))
    bars = ax.bar(x, values, color=["#4C72B0", "#DD8452", "#55A868"])
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() * 1.01,
            f"{val:.1f}",
            ha="center",
            fontsize=9,
        )
    plt.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)


def generate_comparison_report(results: List[BenchmarkResult] | None = None) -> Path:
    """
    Build a markdown report comparing all models.

    If `results` is None, loads the most-recent JSON from results_dir.
    Returns the path to the generated .md file.
    """
    import json

    if results is None:
        results_dir = Path(settings.results_dir)
        json_files = sorted(results_dir.glob("*.json"), key=lambda p: p.stat().st_mtime)
        if not json_files:
            raise FileNotFoundError(
                f"No benchmark result files found in {results_dir}. "
                "Run a benchmark first."
            )
        results = []
        seen_models: set = set()
        for jf in reversed(json_files):
            data = json.loads(jf.read_text())
            model = data["model"]
            if model not in seen_models:
                results.append(BenchmarkResult(**data))
                seen_models.add(model)

    reports_dir = Path(settings.reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)
    date_str = datetime.now().strftime("%Y%m%d")

    # Charts
    model_labels = [r.model for r in results]
    tps_chart = reports_dir / f"tps_{date_str}.png"
    mem_chart = reports_dir / f"memory_{date_str}.png"
    lat_chart = reports_dir / f"latency_{date_str}.png"

    _bar_chart(
        model_labels,
        [r.avg_tokens_per_second for r in results],
        "Tokens / Second by Model",
        "tokens/sec",
        tps_chart,
    )
    _bar_chart(
        model_labels,
        [r.peak_memory_mb for r in results],
        "Peak Memory Usage by Model",
        "MB",
        mem_chart,
    )
    _bar_chart(
        model_labels,
        [r.p95_latency_ms for r in results],
        "P95 Latency by Model",
        "ms",
        lat_chart,
    )

    # Markdown
    report_path = reports_dir / f"model_comparison_{date_str}.md"
    lines = [
        f"# Model Comparison Report — {date_str}\n",
        "## Executive Summary\n",
    ]

    fastest = max(results, key=lambda r: r.avg_tokens_per_second)
    lowest_mem = min(results, key=lambda r: r.peak_memory_mb)
    lines.append(
        f"- **Fastest**: {fastest.model} ({fastest.avg_tokens_per_second:.1f} tokens/sec)\n"
    )
    lines.append(
        f"- **Lowest memory**: {lowest_mem.model} ({lowest_mem.peak_memory_mb:.0f} MB)\n\n"
    )

    lines.append("## Performance Metrics\n\n")
    lines.append(
        "| Model | Quantization | Tokens/sec | P50 ms | P95 ms | P99 ms | TTFT ms | Peak MB |\n"
    )
    lines.append("|---|---|---|---|---|---|---|---|\n")
    for r in results:
        lines.append(
            f"| {r.model} | {r.quantization} "
            f"| {r.avg_tokens_per_second:.1f} "
            f"| {r.p50_latency_ms:.0f} "
            f"| {r.p95_latency_ms:.0f} "
            f"| {r.p99_latency_ms:.0f} "
            f"| {r.avg_time_to_first_token_ms:.0f} "
            f"| {r.peak_memory_mb:.0f} |\n"
        )

    lines.append(f"\n## Latency Distribution\n\n![Latency]({lat_chart.name})\n")
    lines.append(f"\n## Tokens Per Second\n\n![TPS]({tps_chart.name})\n")
    lines.append(f"\n## Memory Usage\n\n![Memory]({mem_chart.name})\n")

    lines.append("\n## Recommendations\n\n")
    lines.append(
        "| Use Case | Recommended Model | Reason |\n|---|---|---|\n"
        f"| Speed-critical | {fastest.model} | Highest tokens/sec |\n"
        f"| Memory-constrained | {lowest_mem.model} | Lowest peak RAM |\n"
        "| Quality-critical | mistral:7b | Largest parameter count |\n"
    )

    report_path.write_text("".join(lines), encoding="utf-8")
    print(f"Report → {report_path}")
    return report_path
