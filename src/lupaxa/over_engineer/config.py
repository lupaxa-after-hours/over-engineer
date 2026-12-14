"""JSON and a small YAML subset for configuration. CLI flags win over both."""

from __future__ import annotations

import json
import os
from pathlib import Path

from .errors import ConfigError

_ENV = {
    "OVER_ENGINEER_LEVEL": "level",
    "OVER_ENGINEER_STYLE": "styles",
    "OVER_ENGINEER_CURRENCY": "currency",
    "OVER_ENGINEER_SEED": "seed",
}


def load_config(path: str | Path) -> dict[str, object]:
    """Load a JSON or YAML configuration file."""
    file = Path(path)
    try:
        text = file.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError(f"could not read {file}") from exc
    if file.suffix.lower() == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ConfigError(f"invalid JSON in {file}: {exc}") from exc
    else:
        data = loads_yaml(text)
    if not isinstance(data, dict):
        raise ConfigError("configuration must be an object")
    return data


def apply_environment(config: dict[str, object]) -> dict[str, object]:
    """Overlay supported environment variables onto a configuration object."""
    updated = dict(config)
    for variable, key in _ENV.items():
        if variable not in os.environ:
            continue
        value = os.environ[variable]
        if key == "styles":
            updated[key] = tuple(part.strip() for part in value.split(",") if part.strip())
        elif key == "seed":
            updated[key] = int(value)
        else:
            updated[key] = value
    return updated


def dumps_yaml(value: object) -> str:
    """Emit a readable YAML document for JSON-like data."""
    return "\n".join(_dump(value, 0)) + "\n"


def loads_yaml(text: str) -> object:
    """Parse the YAML subset used by over-engineer configuration."""
    lines = [line.rstrip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    if not lines:
        return {}
    value, index = _parse_block(lines, 0, 0)
    if index != len(lines):
        raise ConfigError("invalid YAML")
    return value


def _dump(value: object, indent: int) -> list[str]:
    pad = "  " * indent
    if isinstance(value, dict):
        if not value:
            return [f"{pad}{{}}"]
        lines: list[str] = []
        for key, item in value.items():
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}{key}:")
                lines.extend(_dump(item, indent + 1))
            else:
                lines.append(f"{pad}{key}: {_scalar(item)}")
        return lines
    if isinstance(value, list):
        if not value:
            return [f"{pad}[]"]
        lines = []
        for item in value:
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}-")
                lines.extend(_dump(item, indent + 1))
            else:
                lines.append(f"{pad}- {_scalar(item)}")
        return lines
    return [f"{pad}{_scalar(value)}"]


def _scalar(value: object) -> str:
    """Format one YAML scalar, quoting strings that would change type on load."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    if isinstance(value, str) and (_scalar_value(value) != value or any(character in value for character in ":#[]{}&,")):
        return json.dumps(value)
    return str(value)


def _parse_block(lines: list[str], index: int, indent: int) -> tuple[object, int]:
    if index >= len(lines):
        return {}, index
    current = _indent(lines[index])
    if lines[index].lstrip().startswith("- "):
        items: list[object] = []
        while index < len(lines) and _indent(lines[index]) == current and lines[index].lstrip().startswith("- "):
            items.append(_scalar_value(lines[index].lstrip()[2:].strip()))
            index += 1
        return items, index
    mapping: dict[str, object] = {}
    while index < len(lines) and _indent(lines[index]) == indent and ":" in lines[index]:
        key, _, raw = lines[index].strip().partition(":")
        index += 1
        if raw.strip():
            mapping[key] = _scalar_value(raw.strip())
        elif index < len(lines) and _indent(lines[index]) > indent:
            child, index = _parse_block(lines, index, _indent(lines[index]))
            mapping[key] = child
        else:
            mapping[key] = {}
    return mapping, index


def _indent(line: str) -> int:
    return (len(line) - len(line.lstrip(" "))) // 2


def _scalar_value(raw: str) -> object:
    if raw in {"true", "false"}:
        return raw == "true"
    if raw in {"null", "~", ""}:
        return None
    if raw.startswith(("'", '"')):
        return json.loads(raw) if raw.startswith('"') else raw[1:-1]
    try:
        return int(raw)
    except ValueError:
        return raw
