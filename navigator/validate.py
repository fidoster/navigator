"""Minimal JSON-schema check for the subset of JSON Schema used in schemas.py.

Claude's structured output already guarantees the shape. DeepSeek's JSON mode
only guarantees valid JSON, so every answer is checked here before the UI
sees it, whichever provider produced it.
"""


def validate(data, schema, path="$") -> list[str]:
    """Return a list of problems; an empty list means the data is valid."""
    kind = schema.get("type")
    errors: list[str] = []

    if "enum" in schema and data not in schema["enum"]:
        return [f"{path} must be one of {schema['enum']}, got {data!r}"]

    if kind == "object":
        if not isinstance(data, dict):
            return [f"{path} must be an object"]
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in data:
                errors.append(f"{path}.{key} is missing")
        if schema.get("additionalProperties") is False:
            for key in data:
                if key not in props:
                    errors.append(f"{path}.{key} is not allowed")
        for key, sub in props.items():
            if key in data:
                errors.extend(validate(data[key], sub, f"{path}.{key}"))
    elif kind == "array":
        if not isinstance(data, list):
            return [f"{path} must be an array"]
        for i, item in enumerate(data):
            errors.extend(validate(item, schema.get("items", {}), f"{path}[{i}]"))
    elif kind == "string" and not isinstance(data, str):
        errors.append(f"{path} must be a string")
    elif kind == "integer" and (not isinstance(data, int) or isinstance(data, bool)):
        errors.append(f"{path} must be an integer")
    return errors
