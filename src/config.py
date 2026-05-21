"""Configuration: model names, Ollama host, quantization levels."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    """App settings loaded from environment / .env file."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    ollama_host: str = "http://localhost:11434"
    default_model: str = "llama3.2:3b"
    max_retries: int = 1
    request_timeout_seconds: int = 120

    # Models used in comparison study
    comparison_models: List[str] = ["llama3.2:3b", "phi3:mini", "mistral:7b"]

    # Quantization labels (informational; Ollama exposes these via model tags)
    quantization_levels: List[str] = ["FP16", "Q8_0", "Q5_K_M", "Q4_K_M"]

    prompts_file: str = "benchmarks/test_prompts.json"
    results_dir: str = "benchmarks/results"
    reports_dir: str = "reports"


settings = Settings()
