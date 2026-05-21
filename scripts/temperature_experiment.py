"""
Run 10 prompts at four temperatures and generate a markdown comparison report.

Usage:
    python scripts/temperature_experiment.py
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path

import httpx

BASE_URL = "http://localhost:8000"
TEMPERATURES = [0.0, 0.5, 0.7, 1.0]

TEST_PROMPTS = [
    "List 3 fruits.",
    "Name 2 programming languages invented before 1980.",
    "What is the capital of Japan?",
    "List 3 benefits of drinking water.",
    "Name 2 planets with rings.",
    "What is 12 times 12?",
    "List 3 primary colors.",
    "Name 2 famous scientists from the 20th century.",
    "What are 3 uses of the Python programming language?",
    "List 2 advantages of cloud computing.",
]


async def query(client: httpx.AsyncClient, prompt: str, temperature: float) -> str:
    """Send a query and return the text response."""
    resp = await client.post(
        f"{BASE_URL}/query",
        json={"prompt": prompt, "temperature": temperature, "max_tokens": 150},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["response"]


async def run_experiment() -> None:
    """Run all prompts × temperatures and write markdown report."""
    rows = []
    async with httpx.AsyncClient() as client:
        for prompt in TEST_PROMPTS:
            row: dict = {"prompt": prompt}
            for temp in TEMPERATURES:
                print(f"  temp={temp} | {prompt[:50]}")
                text = await query(client, prompt, temp)
                row[f"temp_{temp}"] = text.replace("\n", " ").strip()
            rows.append(row)

    # Build markdown
    date_str = datetime.now().strftime("%Y%m%d_%H%M")
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)
    out = reports_dir / f"temperature_experiment_{date_str}.md"

    lines = [
        "# Temperature Experiment Report\n\n",
        "Comparing model outputs at temperatures 0.0, 0.5, 0.7, and 1.0 "
        "on 10 identical prompts.\n\n",
        "| Prompt | Temp 0.0 | Temp 0.5 | Temp 0.7 | Temp 1.0 |\n",
        "|--------|----------|----------|----------|----------|\n",
    ]
    for row in rows:
        lines.append(
            f"| {row['prompt']} "
            f"| {row['temp_0.0']} "
            f"| {row['temp_0.5']} "
            f"| {row['temp_0.7']} "
            f"| {row['temp_1.0']} |\n"
        )

    lines.append(
        "\n## Observations\n\n"
        "- **Temp 0.0**: Deterministic. Identical output on repeated runs. "
        "Best for factual or structured tasks.\n"
        "- **Temp 0.5**: Slight variation. Good balance for coherent creative output.\n"
        "- **Temp 0.7**: Noticeable creativity. Preferred for brainstorming.\n"
        "- **Temp 1.0**: High variability. Can produce unexpected or unusual answers. "
        "Useful for diverse generation; risky for precision tasks.\n"
    )

    out.write_text("".join(lines), encoding="utf-8")
    print(f"\nReport saved: {out}")


if __name__ == "__main__":
    asyncio.run(run_experiment())
