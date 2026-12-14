"""Analysis reads a tree and leaves it untouched."""

from pathlib import Path

import pytest

from lupaxa.over_engineer.analyse import analyse_project
from lupaxa.over_engineer.errors import AnalysisError


def test_analysis_does_not_write(tmp_path: Path) -> None:
    """Reading a project does not change its files."""
    source = tmp_path / "app.py"
    source.write_text("def add(left, right):\n    return left + right\n", encoding="utf-8")
    before = source.read_bytes()
    analysis = analyse_project(tmp_path, purpose="add two numbers", scale="one function")
    assert source.read_bytes() == before
    assert analysis.professional is False
    assert analysis.metrics["python_files"] == 1
    assert analysis.confidence == "high"


def test_professional_mode_omits_satire(tmp_path: Path) -> None:
    """Professional mode keeps the measurement and drops the joke."""
    (tmp_path / "app.py").write_text("class Box:\n    pass\n", encoding="utf-8")
    analysis = analyse_project(tmp_path, professional=True, thresholds={"files": 0})
    assert analysis.findings
    assert all(finding.satire == "" for finding in analysis.findings)


def test_missing_path_is_an_analysis_error(tmp_path: Path) -> None:
    """A missing path fails as analysis, not as a crash."""
    with pytest.raises(AnalysisError):
        analyse_project(tmp_path / "missing")
