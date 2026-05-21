"""Typer CLI — query, chat, benchmark, compare."""

import asyncio
import json
from typing import Optional

import httpx
import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="Local AI Assistant CLI")
console = Console()
BASE_URL = "http://localhost:8000"


def _post(path: str, body: dict) -> dict:
    """Synchronous POST helper."""
    with httpx.Client(timeout=300) as client:
        resp = client.post(f"{BASE_URL}{path}", json=body)
        resp.raise_for_status()
        return resp.json()


def _get(path: str) -> dict | list:
    """Synchronous GET helper."""
    with httpx.Client(timeout=30) as client:
        resp = client.get(f"{BASE_URL}{path}")
        resp.raise_for_status()
        return resp.json()


@app.command()
def query(
    prompt: str = typer.Argument(..., help="Prompt to send to the model"),
    temperature: float = typer.Option(0.0, "--temperature", "-t", help="Sampling temperature"),
    model: Optional[str] = typer.Option(None, "--model", "-m", help="Override active model"),
) -> None:
    """Send a single query to the local model and print the response."""
    payload: dict = {"prompt": prompt, "temperature": temperature}
    if model:
        payload["model"] = model

    console.print(f"[dim]Querying model…[/dim]")
    try:
        result = _post("/query", payload)
    except httpx.HTTPError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(1)

    console.print(f"\n[bold green]Response:[/bold green] {result['response']}")
    console.print(
        f"[dim]Model: {result['model']} | "
        f"{result['tokens_per_second']:.1f} tok/s | "
        f"{result['total_latency_ms']:.0f} ms total | "
        f"validated={result['validated']}[/dim]"
    )


@app.command()
def chat(
    model: Optional[str] = typer.Option(None, "--model", "-m"),
) -> None:
    """Start an interactive chat session (type 'exit' to quit)."""
    console.print("[bold]Local AI Assistant Chat[/bold] — type [italic]exit[/italic] to quit\n")
    while True:
        try:
            prompt = console.input("[bold blue]You:[/bold blue] ")
        except (EOFError, KeyboardInterrupt):
            break
        if prompt.strip().lower() in ("exit", "quit", "q"):
            break
        payload: dict = {"prompt": prompt, "temperature": 0.7}
        if model:
            payload["model"] = model
        try:
            result = _post("/query", payload)
        except httpx.HTTPError as exc:
            console.print(f"[red]Error:[/red] {exc}")
            continue
        console.print(f"[bold green]Assistant:[/bold green] {result['response']}")
        console.print(
            f"[dim]{result['tokens_per_second']:.1f} tok/s | "
            f"{result['total_latency_ms']:.0f} ms[/dim]\n"
        )


@app.command()
def benchmark(
    model: str = typer.Option("llama3.2:3b", "--model", "-m", help="Model to benchmark"),
) -> None:
    """Run the full prompt suite against one model and display metrics."""
    console.print(f"Benchmarking [bold]{model}[/bold] …")
    try:
        result = _post("/benchmark", {"model": model})
    except httpx.HTTPError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(1)

    table = Table(title=f"Benchmark — {result['model']}")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", justify="right")

    table.add_row("Quantization", result["quantization"])
    table.add_row("Prompts tested", str(result["test_prompts_count"]))
    table.add_row("Avg tokens/sec", f"{result['avg_tokens_per_second']:.1f}")
    table.add_row("P50 latency", f"{result['p50_latency_ms']:.0f} ms")
    table.add_row("P95 latency", f"{result['p95_latency_ms']:.0f} ms")
    table.add_row("P99 latency", f"{result['p99_latency_ms']:.0f} ms")
    table.add_row("Avg TTFT", f"{result['avg_time_to_first_token_ms']:.0f} ms")
    table.add_row("Peak memory", f"{result['peak_memory_mb']:.0f} MB")
    table.add_row("Duration", f"{result['total_test_duration_seconds']:.1f} s")

    console.print(table)


@app.command()
def compare() -> None:
    """Run the full comparison study across all configured models."""
    console.print("Running full comparison study (this may take 10–20 minutes) …")
    try:
        models_raw: list = _get("/models")  # type: ignore
    except httpx.HTTPError:
        models_raw = []

    import subprocess, sys

    result = subprocess.run(
        [sys.executable, "-c",
         "import asyncio; from src.benchmarking.comparison import run_comparison; "
         "from src.benchmarking.reporter import generate_comparison_report; "
         "results = asyncio.run(run_comparison()); generate_comparison_report(results)"],
        capture_output=False,
    )
    if result.returncode != 0:
        console.print("[red]Comparison study failed.[/red]")
        raise typer.Exit(result.returncode)
    console.print("[green]Done![/green] Report saved in reports/")


@app.command()
def models() -> None:
    """List locally available Ollama models."""
    try:
        data: list = _get("/models")  # type: ignore
    except httpx.HTTPError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(1)

    table = Table(title="Available Models")
    table.add_column("Name", style="cyan")
    table.add_column("Size")
    table.add_column("Modified")

    for m in data:
        size_gb = m.get("size", 0) / 1e9
        table.add_row(m.get("name", ""), f"{size_gb:.1f} GB", m.get("modified_at", ""))
    console.print(table)


if __name__ == "__main__":
    app()
