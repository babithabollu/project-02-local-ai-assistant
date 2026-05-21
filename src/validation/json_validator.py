"""JSON schema validation with one-retry fallback."""

import json
from typing import Any, Dict, Optional, Tuple

from jsonschema import validate, ValidationError as JsonSchemaError


class JSONValidator:
    """Parse and validate LLM text output against a JSON schema."""

    def validate(
        self, text: str, schema: Dict[str, Any]
    ) -> Tuple[Any, Optional[str]]:
        """
        Try to parse `text` as JSON and validate against `schema`.

        Returns (parsed_data, error_message).
        error_message is None on success.
        """
        # Strip markdown code fences if present
        cleaned = text.strip()
        if cleaned.startswith("```"):
            lines = cleaned.splitlines()
            # drop first and last fence lines
            cleaned = "\n".join(lines[1:-1]) if len(lines) > 2 else cleaned

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            return None, f"JSON parse error: {exc}"

        try:
            validate(instance=data, schema=schema)
        except JsonSchemaError as exc:
            return None, f"Schema validation error: {exc.message}"

        return data, None

    def build_retry_prompt(
        self, original_prompt: str, error: str, schema: Dict[str, Any]
    ) -> str:
        """Construct a corrective prompt that includes the original error."""
        schema_str = json.dumps(schema, indent=2)
        return (
            f"{original_prompt}\n\n"
            f"Your previous response was invalid. Error: {error}\n"
            f"Please respond with ONLY valid JSON matching this schema:\n{schema_str}"
        )


json_validator = JSONValidator()
