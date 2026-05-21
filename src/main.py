"""FastAPI application — all endpoints."""

import asyncio
from contextlib import asynccontextmanager
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from src.config import settings
from src.inference.model_manager import model_manager
from src.inference.ollama_client import ollama_client
from src.models import (
    BenchmarkRequest,
    BenchmarkResult,
    ModelSwitchRequest,
    QueryRequest,
    QueryResponse,
)
from src.ui import UI_HTML
from src.validation.json_validator import json_validator
from src.benchmarking.performance import benchmark_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: verify Ollama is reachable and list available models."""
    try:
        models = await ollama_client.list_models()
        names = [m["name"] for m in models]
        print(f"Ollama OK — models available: {names}")
    except Exception as exc:
        print(f"WARNING: Could not reach Ollama at {settings.ollama_host}: {exc}")
    yield
    await ollama_client.close()


app = FastAPI(
    title="Local AI Assistant",
    version="1.0.0",
    description="Privacy-first offline assistant with model benchmarking",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

Instrumentator().instrument(app).expose(app)


@app.get("/health")
async def health() -> Dict[str, str]:
    """Liveness probe."""
    return {"status": "healthy", "service": "local-ai-assistant", "version": "1.0.0"}


@app.get("/ui", response_class=HTMLResponse)
async def ui() -> str:
    """Self-hosted browser UI."""
    return UI_HTML


@app.get("/models")
async def list_models() -> List[Dict[str, Any]]:
    """List models available in local Ollama."""
    return await ollama_client.list_models()


@app.post("/switch")
async def switch_model(request: ModelSwitchRequest) -> Dict[str, str]:
    """Switch the active model."""
    try:
        active = await model_manager.switch(request.model)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"active_model": active}


@app.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest) -> QueryResponse:
    """Query the active model with optional JSON schema validation."""
    model = request.model or model_manager.active_model

    raw = await ollama_client.generate(
        prompt=request.prompt,
        model=model,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
    )

    if request.json_schema is None:
        return QueryResponse(
            prompt=request.prompt,
            response=raw.text,
            model=raw.model,
            tokens_generated=raw.tokens_generated,
            time_to_first_token_ms=raw.time_to_first_token_ms,
            total_latency_ms=raw.total_latency_ms,
            tokens_per_second=raw.tokens_per_second,
            validated=True,
        )

    # Attempt validation
    data, error = json_validator.validate(raw.text, request.json_schema)
    if error is None:
        return QueryResponse(
            prompt=request.prompt,
            response=data,
            model=raw.model,
            tokens_generated=raw.tokens_generated,
            time_to_first_token_ms=raw.time_to_first_token_ms,
            total_latency_ms=raw.total_latency_ms,
            tokens_per_second=raw.tokens_per_second,
            validated=True,
        )

    # One retry with corrective prompt
    retry_prompt = json_validator.build_retry_prompt(
        request.prompt, error, request.json_schema
    )
    retry_raw = await ollama_client.generate(
        prompt=retry_prompt,
        model=model,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
    )
    retry_data, retry_error = json_validator.validate(retry_raw.text, request.json_schema)
    validated = retry_error is None

    return QueryResponse(
        prompt=request.prompt,
        response=retry_data if validated else retry_raw.text,
        model=retry_raw.model,
        tokens_generated=retry_raw.tokens_generated,
        time_to_first_token_ms=retry_raw.time_to_first_token_ms,
        total_latency_ms=retry_raw.total_latency_ms,
        tokens_per_second=retry_raw.tokens_per_second,
        validated=validated,
    )


@app.post("/benchmark", response_model=BenchmarkResult)
async def benchmark(request: BenchmarkRequest) -> BenchmarkResult:
    """Run the full prompt suite against one model and return metrics."""
    try:
        result = await benchmark_model(
            model=request.model,
            prompt_ids=request.prompt_ids,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return result
