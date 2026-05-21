# Local AI Assistant with Model Benchmarking

> Privacy-first offline assistant with rigorous performance analysis across 3+ small language models

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-009688?style=flat&logo=fastapi&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Local_Inference-000000?style=flat&logo=ollama&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-2.7+-E92063?style=flat&logo=pydantic&logoColor=white)
![Typer](https://img.shields.io/badge/Typer-CLI-009688?style=flat&logo=typer&logoColor=white)
![Prometheus](https://img.shields.io/badge/Prometheus-Metrics-E6522C?style=flat&logo=prometheus&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-8.2+-0A9EDC?style=flat&logo=pytest&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat&logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

---

## Table of Contents

- [Project Description](#project-description)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Model Selection](#model-selection)
- [How to Install and Run](#how-to-install-and-run)
- [Browser UI](#browser-ui)
- [How to Use](#how-to-use)
- [Environment Variables](#environment-variables)
- [Project Structure](#project-structure)
- [Running Tests](#running-tests)
- [What This Teaches](#what-this-teaches)
- [Challenges](#challenges)
- [API Reference](#api-reference)

---

## Project Description

A production-ready local AI assistant that runs entirely offline using small language models (3-7B parameters). Built to demonstrate model optimization and systematic evaluation: rigorous benchmarking suite measuring tokens/sec and latency, JSON schema validation with retry logic, temperature variance analysis, and multi-model comparison study with quality vs speed trade-offs.

Designed for: AI engineers building privacy-first systems, teams deploying models on edge devices, learners who want to understand local inference trade-offs.

What makes it different: Full benchmarking framework with 45 test prompts across 5 task types, automated comparison reports, quantization analysis, and documented decision framework for model selection.

---

## Architecture

The architecture is split into three views: the real-time query path, the benchmarking pipeline, and the optional Docker Compose deployment layout. In the query flow, the browser UI or CLI sends a prompt to FastAPI, FastAPI calls Ollama for local inference, optional JSON validation runs on the model output, and the response returns with latency and token metrics. The same stack can also run benchmark prompts across multiple models to compare speed, memory, and latency.

### Query & Inference Pipeline
![Query and Inference Pipeline](images/01.png)

### Benchmarking & Model Comparison Pipeline
![Benchmarking and Model Comparison Pipeline](images/02.png)

### Full System (Docker Compose)
![Full System Architecture](images/03.png)

---

## Tech Stack

| Technology | Role | Version |
|---|---|---|
| Python | Core language | 3.11+ |
| Ollama | Local model inference | Latest |
| FastAPI | API framework | 0.111+ |
| Pydantic | Request/response schemas | 2.7+ |
| pydantic-settings | Env-based configuration | 2.2+ |
| jsonschema | JSON schema validation | 4.22+ |
| psutil | Memory/CPU monitoring | 5.9+ |
| httpx | Async HTTP client | 0.27+ |
| Typer | CLI framework | 0.12+ |
| Rich | Terminal output formatting | 13.7+ |
| matplotlib | Benchmark chart generation | 3.8+ |
| numpy | Percentile/stats calculation | 1.26+ |
| pandas | Data analysis | 2.2+ |
| pytest | Testing framework | 8.2+ |
| Prometheus FastAPI Instrumentator | Metrics | 7.0+ |

---

## Model Selection

The project includes three local models to show different speed, size, and quality trade-offs:

| Model | Why included |
|---|---|
| `llama3.2:3b` | Fast, lightweight, good for simple local assistant use |
| `phi3:mini` | Small but strong reasoning for its size; useful comparison against Llama 3.2 |
| `mistral:7b` | Larger model, usually better quality, but slower and heavier |

---

## How to Install and Run

### Prerequisites

- Python 3.11+
- Ollama installed ([ollama.com](https://ollama.com)) — or Docker for containerized Ollama
- 8–16 GB RAM (for 3–7B models)
- Bash, WSL, or Git Bash for the helper scripts in `scripts/` on Windows

### Steps

**1. Install Ollama and models**
```bash
bash scripts/install_models.sh
# Downloads Llama 3.2 3B, Phi-3 Mini, Mistral 7B (~15 GB total)
```

**2. Install Python dependencies**
```bash
pip install -r requirements.txt
```

**3. Configure environment**
```bash
cp .env.example .env
# Edit .env if Ollama runs on a non-default host or port
```

**4. Start the API**
```bash
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

**5. Test a query**
```bash
# Requires the API from step 4 to be running
python cli/main.py query "Explain quantum computing in simple terms"
```

**6. Open the browser UI**
```text
http://localhost:8000/ui
```

**7. Run benchmark**
```bash
python cli/main.py benchmark --model llama3.2:3b
# Output: tokens/sec, P50/P95/P99 latency, peak memory
```

### Docker (optional)

```bash
# GPU (NVIDIA): use docker-compose.yml as-is
docker compose up -d

# CPU-only: remove the deploy.resources block from docker-compose.yml first
docker compose up -d

# Pull models into the Docker Ollama volume
docker compose exec ollama ollama pull llama3.2:3b
docker compose exec ollama ollama pull phi3:mini
docker compose exec ollama ollama pull mistral:7b

# Check the API
curl http://localhost:8000/health
```

---

## Browser UI

The self-hosted UI runs from the same FastAPI server:

```bash
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

Open:

```text
http://localhost:8000/ui
```

If port `8000` is already in use, start the app on `8001`:

```bash
python -m uvicorn src.main:app --host 127.0.0.1 --port 8001 --app-dir .
```

Then open:

```text
http://localhost:8001/ui
```

The UI submits prompts to `/query`, lists models from `/models`, and displays response metrics for tokens, speed, latency, and validation status.

For faster interactive use, the UI defaults to `llama3.2:3b` with `80` max tokens. Larger models such as `mistral:7b` are slower, especially on the first request while Ollama loads the model.

---

## How to Use

Start the API before using the CLI:

```bash
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

**CLI Mode:**
```bash
# One-shot query
python cli/main.py query "What is the capital of France?"

# Interactive chat
python cli/main.py chat

# Benchmark single model
python cli/main.py benchmark --model mistral:7b

# Full comparison study (3 models x 45 prompts each)
python cli/main.py compare
# Generates raw JSON in benchmarks/results/ and reports/model_comparison_YYYYMMDD.md

# List available models
python cli/main.py models
```

**API Mode:**
```bash
# Simple query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Explain recursion", "temperature": 0.0, "model": "llama3.2:3b"}'

# Query with JSON schema validation + auto-retry
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "List 3 programming languages",
    "temperature": 0.0,
    "json_schema": {
      "type": "object",
      "properties": {
        "languages": {"type": "array", "items": {"type": "string"}}
      },
      "required": ["languages"]
    }
  }'

# Switch active model
curl -X POST http://localhost:8000/switch \
  -H "Content-Type: application/json" \
  -d '{"model": "phi3:mini"}'

# Run benchmark
curl -X POST http://localhost:8000/benchmark \
  -H "Content-Type: application/json" \
  -d '{"model": "llama3.2:3b"}'

# Run benchmark against a subset of prompt IDs
curl -X POST http://localhost:8000/benchmark \
  -H "Content-Type: application/json" \
  -d '{"model": "llama3.2:3b", "prompt_ids": [1, 2, 3]}'
```

**Experiments:**
```bash
# Temperature variance study — compares temp 0.0 / 0.5 / 0.7 / 1.0
python scripts/temperature_experiment.py
# Output: reports/temperature_experiment_YYYYMMDD_HHMM.md

# Quantization quality vs speed study
python scripts/quantization_study.py
# Output: reports/quantization_study_YYYYMMDD_HHMM.md

# Generate full comparison report from saved results
bash scripts/generate_report.sh
# Requires benchmark JSON files in benchmarks/results/
```

**Try these scenarios:**
- `"Write a Python function to reverse a string"` — tests code generation
- `"Explain recursion"` — tests reasoning; compare temp 0.0 vs 0.7
- `"List 5 fruits in JSON"` — tests structured output validation + retry

**Check API health:**
```bash
curl http://localhost:8000/health
# {"status":"healthy","service":"local-ai-assistant","version":"1.0.0"}
```

**Open browser UI:**
```text
http://localhost:8000/ui
```

**View Prometheus metrics:**
```bash
curl http://localhost:8000/metrics
```

---

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `OLLAMA_HOST` | No | `http://localhost:11434` | Ollama server URL |
| `DEFAULT_MODEL` | No | `llama3.2:3b` | Model loaded on startup |
| `MAX_RETRIES` | No | `1` | Configured JSON validation retry count; current API flow performs one corrective retry |
| `REQUEST_TIMEOUT_SECONDS` | No | `120` | Per-request Ollama timeout |

---

## Project Structure

```
02-local-ai-assistant/
├── src/
│   ├── main.py                  # FastAPI app + all endpoints
│   ├── models.py                # Pydantic schemas
│   ├── config.py                # Env-driven settings
│   ├── inference/
│   │   ├── ollama_client.py     # Ollama HTTP wrapper + timing metrics
│   │   └── model_manager.py     # Active model tracking + switching
│   ├── validation/
│   │   └── json_validator.py    # Schema validation + retry logic
│   └── benchmarking/
│       ├── performance.py       # Per-model benchmark runner (P50/P95/P99)
│       ├── comparison.py        # Multi-model orchestration
│       └── reporter.py          # Markdown + PNG chart generation
├── cli/
│   └── main.py                  # Typer CLI (query/chat/benchmark/compare)
├── tests/
│   ├── test_inference.py        # Ollama client unit tests
│   ├── test_validation.py       # JSON validator unit tests
│   └── test_benchmarking.py     # Benchmark metric accuracy tests
├── benchmarks/
│   ├── test_prompts.json        # 45 standardized prompts (5 task types)
│   └── results/                 # Benchmark output JSON (gitignored)
├── reports/                     # Generated markdown + PNG reports
├── images/                      # Architecture diagrams for README
├── scripts/
│   ├── install_models.sh        # Pull Llama 3.2 3B, Phi-3 Mini, Mistral 7B
│   ├── run_benchmark.sh         # Benchmark all models sequentially
│   ├── generate_report.sh       # Create comparison markdown
│   ├── temperature_experiment.py
│   └── quantization_study.py
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Running Tests

```bash
# Full suite
pytest tests/ -v

# Single file
pytest tests/test_validation.py

# Single test
pytest tests/test_validation.py::test_valid_json_passes
```

Tests use mocks — no running Ollama instance required.

---

## What This Teaches

| What You Built | Skill Demonstrated |
|---|---|
| Ollama local inference | Running SLMs on consumer hardware |
| Systematic benchmarking | Tokens/sec, P50/P95/P99 latency measurement |
| JSON schema validation + retry | Controlling stochastic model outputs |
| Multi-model comparison study | Data-driven model selection framework |
| Quantization analysis | Quality vs speed trade-offs (Q4 to FP16) |
| Temperature experiments | Understanding and exploiting model stochasticity |
| CLI tool with Typer + Rich | Production-grade developer UX |
| Prometheus instrumentation | Observability in ML systems |

---

## Challenges

- **TTFT variance** — First-token latency varied 300–800 ms. Traced to Ollama cold-start KV cache miss. Solution: keep model loaded in memory between requests.
- **JSON parsing failures** — LLM produced valid JSON ~68% of the time initially. Added retry with inline error feedback → 94% success rate on structured prompts.
- **Memory profiling accuracy** — psutil showed RSS spikes exceeding model size. Discovered Ollama's KV cache allocates ahead. Documented in benchmark results.
- **Quantization quality** — Q4_K_M showed ~15% quality degradation on reasoning tasks but only ~3% on factual retrieval. Recommendation: use Q5_K_M for reasoning, Q4_K_M for retrieval.

---

## API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/health` | GET | Liveness check |
| `/ui` | GET | Self-hosted browser UI |
| `/metrics` | GET | Prometheus metrics |
| `/models` | GET | List locally available Ollama models |
| `/switch` | POST | Switch active model |
| `/query` | POST | Query model with optional JSON schema validation |
| `/benchmark` | POST | Run prompt suite and return P50/P95/P99 metrics |

**POST /query request body:**
```json
{
  "prompt": "List 3 fruits in JSON",
  "temperature": 0.0,
  "max_tokens": 300,
  "model": "llama3.2:3b",
  "json_schema": {
    "type": "object",
    "properties": {
      "fruits": {"type": "array", "items": {"type": "string"}}
    },
    "required": ["fruits"]
  }
}
```

**POST /query response:**
```json
{
  "prompt": "List 3 fruits in JSON",
  "response": {"fruits": ["Apple", "Banana", "Orange"]},
  "model": "llama3.2:3b",
  "tokens_generated": 18,
  "time_to_first_token_ms": 142.3,
  "total_latency_ms": 820.5,
  "tokens_per_second": 41.2,
  "validated": true
}
```

**POST /benchmark request body:**
```json
{
  "model": "llama3.2:3b",
  "prompt_ids": [1, 2, 3]
}
```

**POST /benchmark response:**
```json
{
  "model": "llama3.2:3b",
  "quantization": "Q4_K_M",
  "test_prompts_count": 45,
  "avg_tokens_per_second": 42.3,
  "p50_latency_ms": 780,
  "p95_latency_ms": 1240,
  "p99_latency_ms": 1890,
  "avg_time_to_first_token_ms": 155,
  "peak_memory_mb": 6800,
  "avg_memory_mb": 6650,
  "total_test_duration_seconds": 187.4
}
```
