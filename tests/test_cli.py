"""Command routing, exit codes, and direct problem input."""

import json
from pathlib import Path

from lupaxa.over_engineer.cli import main


def test_problem_without_generate_command(capsys) -> None:
    """A bare problem is generation, and the disclaimer is in the text."""
    code = main(["Count how many teas the office drinks", "--seed", "1", "--no-colour"])
    captured = capsys.readouterr()
    assert code == 0
    assert "fictional satire" in captured.out


def test_unknown_style_exits_2(capsys) -> None:
    """An unknown style is a usage failure."""
    code = main(["generate", "Add two numbers", "--style", "nope"])
    captured = capsys.readouterr()
    assert code == 2
    assert "unknown style" in captured.err


def test_analyse_fail_over_exits_1(tmp_path: Path, capsys) -> None:
    """A score above the CI threshold exits 1."""
    (tmp_path / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
    code = main(["analyse", str(tmp_path), "--fail-over", "0", "--threshold", "files=1", "--format", "json"])
    captured = capsys.readouterr()
    assert code == 1
    assert "heuristic score" in captured.err


def test_examples_lists_built_in_problems(capsys) -> None:
    """The examples command prints the built-in problems as JSON."""
    code = main(["examples", "--format", "json"])
    captured = capsys.readouterr()
    assert code == 0
    payload = json.loads(captured.out)
    assert "Add two numbers together" in payload["examples"]


def test_validate_rejects_an_unknown_template_field(tmp_path: Path) -> None:
    """A template field outside the allowed set fails validation."""
    config = tmp_path / "over-engineer.yaml"
    config.write_text("templates:\n  - '{unknown} thing'\n", encoding="utf-8")
    assert main(["validate", str(config)]) == 2


def test_compare_reports_a_rise(tmp_path: Path, capsys) -> None:
    """Compare names a metric that increased."""
    left = tmp_path / "left.json"
    right = tmp_path / "right.json"
    left.write_text(json.dumps({"metrics": {"files": 1}}), encoding="utf-8")
    right.write_text(json.dumps({"metrics": {"files": 4}}), encoding="utf-8")
    code = main(["compare", str(left), str(right), "--format", "json"])
    captured = capsys.readouterr()
    assert code == 0
    assert "files" in json.loads(captured.out)["increased"]
