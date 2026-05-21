"""Pydantic schemas for requests, responses, and benchmark results."""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class QueryRequest(BaseModel):
    """Incoming query to the local model."""

    prompt: str = Field(..., min_length=1, max_length=2000)
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    max_tokens: int = Field(default=300, ge=10, le=2000)
    json_schema: Optional[Dict[str, Any]] = None
    model: Optional[str] = None  # override active model for this request


class QueryResponse(BaseModel):
    """Response from the local model."""

    prompt: str
    response: Any  # str or dict when JSON mode
    model: str
    tokens_generated: int
    time_to_first_token_ms: float
    total_latency_ms: float
    tokens_per_second: float
    validated: bool


class BenchmarkRequest(BaseModel):
    """Parameters for a benchmark run."""

    model: str = Field(default="llama3.2:3b")
    prompt_ids: Optional[List[int]] = None  # subset; None = all


class BenchmarkResult(BaseModel):
    """Aggregate performance metrics for one model over a prompt set."""

    model: str
    quantization: str
    test_prompts_count: int
    avg_tokens_per_second: float
    p50_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
    avg_time_to_first_token_ms: float
    peak_memory_mb: float
    avg_memory_mb: float
    total_test_duration_seconds: float


class ModelSwitchRequest(BaseModel):
    """Switch the active model."""

    model: str
