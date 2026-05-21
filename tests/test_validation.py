"""Tests for JSON schema validation and retry logic."""

import pytest
from src.validation.json_validator import JSONValidator


class PersonSchema:
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "age": {"type": "integer"},
        },
        "required": ["name", "age"],
    }


def test_valid_json_passes():
    """Valid JSON matching schema returns data with no error."""
    validator = JSONValidator()
    data, error = validator.validate('{"name": "Alice", "age": 30}', PersonSchema.schema)
    assert error is None
    assert data["name"] == "Alice"
    assert data["age"] == 30


def test_invalid_json_returns_error():
    """Malformed JSON returns parse error."""
    validator = JSONValidator()
    data, error = validator.validate("not valid json", PersonSchema.schema)
    assert data is None
    assert "JSON parse error" in error


def test_schema_mismatch_returns_error():
    """Valid JSON that doesn't match schema returns validation error."""
    validator = JSONValidator()
    data, error = validator.validate('{"name": "Bob"}', PersonSchema.schema)
    assert data is None
    assert "Schema validation error" in error


def test_markdown_fenced_json_extracted():
    """Strips ```json ... ``` fences before parsing."""
    validator = JSONValidator()
    text = '```json\n{"name": "Eve", "age": 25}\n```'
    data, error = validator.validate(text, PersonSchema.schema)
    assert error is None
    assert data["name"] == "Eve"


def test_build_retry_prompt_includes_error():
    """Retry prompt contains the original error message."""
    validator = JSONValidator()
    prompt = validator.build_retry_prompt(
        "Give me a person", "JSON parse error: line 1", PersonSchema.schema
    )
    assert "JSON parse error" in prompt
    assert "Give me a person" in prompt
