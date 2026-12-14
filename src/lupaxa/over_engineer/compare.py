"""Compare two saved analyses or two saved proposals."""

from __future__ import annotations

from .errors import ConfigError


def compare_results(left: dict[str, object], right: dict[str, object]) -> dict[str, object]:
    """Report metrics that rose, fell, or stayed put."""
    left_metrics = _metrics(left)
    right_metrics = _metrics(right)
    increased = [name for name in sorted(set(left_metrics) | set(right_metrics)) if right_metrics.get(name, 0) > left_metrics.get(name, 0)]
    decreased = [name for name in sorted(set(left_metrics) | set(right_metrics)) if right_metrics.get(name, 0) < left_metrics.get(name, 0)]
    unchanged = [name for name in sorted(set(left_metrics) & set(right_metrics)) if right_metrics[name] == left_metrics[name]]
    return {"increased": increased, "decreased": decreased, "unchanged": unchanged, "left": left_metrics, "right": right_metrics}


def _metrics(payload: dict[str, object]) -> dict[str, int]:
    if "metrics" in payload and isinstance(payload["metrics"], dict):
        return {str(key): int(value) for key, value in payload["metrics"].items()}
    score = payload.get("score")
    if isinstance(score, dict) and isinstance(score.get("components"), dict):
        return {str(key): int(value) for key, value in score["components"].items()}
    raise ConfigError("a comparison needs an analysis or a proposal with scores")
