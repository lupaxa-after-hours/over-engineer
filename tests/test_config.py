"""Configuration files, environment overrides, and the AI boundary."""

from pathlib import Path

import pytest

from lupaxa.over_engineer.ai import generation_prompt, proposal_from_model
from lupaxa.over_engineer.config import apply_environment, dumps_yaml, loads_yaml
from lupaxa.over_engineer.errors import AiError


def test_yaml_round_trip() -> None:
    """The YAML subset keeps strings, lists, and integers."""
    payload = {"level": "2", "styles": ["startup", "agile"], "seed": 3}
    loaded = loads_yaml(dumps_yaml(payload))
    assert loaded == payload


def test_environment_overrides_level(monkeypatch: pytest.MonkeyPatch) -> None:
    """An environment variable beats the file and loses to an explicit flag later."""
    monkeypatch.setenv("OVER_ENGINEER_LEVEL", "5")
    monkeypatch.setenv("OVER_ENGINEER_STYLE", "legacy, security")
    updated = apply_environment({"level": "1", "styles": ["enterprise"]})
    assert updated["level"] == "5"
    assert updated["styles"] == ("legacy", "security")


def test_json_config_loads(tmp_path: Path) -> None:
    """A JSON configuration file loads as an object."""
    from lupaxa.over_engineer.config import load_config

    path = tmp_path / "over-engineer.json"
    path.write_text('{"currency": "EUR", "seed": 9}\n', encoding="utf-8")
    assert load_config(path)["currency"] == "EUR"


def test_ai_refuses_project_notes_without_permission() -> None:
    """Project contents are not placed in a prompt unless the operator allows it."""
    with pytest.raises(AiError):
        generation_prompt("Add two numbers", allow_project_data=False, project_notes="private tree")


def test_ai_rejects_unstructured_output() -> None:
    """Model text that is not a proposal is an AI failure."""
    with pytest.raises(AiError):
        proposal_from_model("certainly, here is an architecture")
