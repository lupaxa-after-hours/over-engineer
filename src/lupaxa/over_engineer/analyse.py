"""Read-only project analysis. Nothing here writes, installs, or executes project code."""

from __future__ import annotations

import ast
import fnmatch
from pathlib import Path

from .catalog import ANALYSIS_RULES
from .errors import AnalysisError
from .model import DISCLAIMER, Analysis, Finding

SKIP_DIRS = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        ".venv",
        "venv",
        "node_modules",
        "site",
        "dist",
        "build",
        "__pycache__",
        ".mypy_cache",
        ".ruff_cache",
        ".pytest_cache",
        ".makefiles",
        "cursor-docs",
        ".tox",
        "target",
        "vendor",
    }
)
MANIFESTS = frozenset({"pyproject.toml", "requirements.txt", "package.json", "go.mod", "Cargo.toml", "Gemfile", "pom.xml"})
DEFAULT_THRESHOLDS: dict[str, int] = {
    "dependencies": 40,
    "files": 400,
    "classes": 150,
    "inheritance": 4,
    "module_depth": 6,
    "complexity": 20,
    "configuration": 25,
    "infrastructure": 8,
    "abstractions": 30,
    "wrappers": 20,
    "services": 12,
}


def analyse_project(
    path: str | Path,
    *,
    purpose: str = "",
    scale: str = "",
    professional: bool = False,
    thresholds: dict[str, int] | None = None,
    suppress: tuple[str, ...] = (),
    include: tuple[str, ...] = (),
    exclude: tuple[str, ...] = (),
) -> Analysis:
    """Inspect a file or directory without executing or modifying it."""
    root = Path(path)
    if not root.exists():
        raise AnalysisError(f"path does not exist: {root}")
    limits = dict(DEFAULT_THRESHOLDS)
    if thresholds:
        unknown = [name for name in thresholds if name not in limits]
        if unknown:
            raise AnalysisError(f"unknown threshold {unknown[0]!r}")
        limits.update(thresholds)
    files = _files(root, include, exclude)
    metrics = _measure(root, files)
    findings = _findings(root, metrics, limits, purpose, scale, professional, suppress)
    for _name, rule in ANALYSIS_RULES.items():
        extra = rule(root, metrics, limits)
        if isinstance(extra, Finding) and not _suppressed(extra, suppress):
            findings.append(extra)
        elif isinstance(extra, list):
            findings.extend(item for item in extra if isinstance(item, Finding) and not _suppressed(item, suppress))
    scores = _scores(metrics, limits)
    overall = round(sum(scores.values()) / len(scores)) if scores else 0
    confidence = "low"
    if metrics["python_files"]:
        confidence = "high" if purpose or scale else "medium"
    limitations = [
        "Only files on disk were read. Project code was not executed.",
        "Inheritance depth is measured inside each Python file, not across imports.",
        "A pattern is not treated as unnecessary merely because it is present.",
        "Transitive dependencies are counted only when a lock or manifest lists them.",
    ]
    return Analysis(
        path=str(root),
        purpose=purpose,
        professional=professional,
        metrics=metrics,
        scores=scores,
        overall=max(0, min(100, overall)),
        confidence=confidence,
        limitations=limitations,
        findings=findings,
        disclaimer=DISCLAIMER,
    )


def _files(root: Path, include: tuple[str, ...], exclude: tuple[str, ...]) -> list[Path]:
    if root.is_file():
        return [root]
    found: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        relative = path.relative_to(root).as_posix()
        if include and not any(fnmatch.fnmatch(relative, pattern) for pattern in include):
            continue
        if any(fnmatch.fnmatch(relative, pattern) for pattern in exclude):
            continue
        found.append(path)
    return found


def _measure(root: Path, files: list[Path]) -> dict[str, int]:
    names = (
        "files",
        "lines",
        "python_files",
        "classes",
        "functions",
        "abstract_classes",
        "inheritance",
        "dependencies",
        "config_files",
        "wrappers",
        "factories",
        "singletons",
        "plugins",
        "complexity",
        "cognitive",
        "infra_files",
        "ci_files",
        "service_files",
        "doc_files",
        "test_files",
        "module_depth",
    )
    metrics = dict.fromkeys(names, 0)
    metrics["files"] = len(files)
    for path in files:
        relative = path.relative_to(root) if root.is_dir() else path
        metrics["module_depth"] = max(metrics["module_depth"], len(relative.parts))
        name = path.name
        if name in MANIFESTS or name.startswith("requirements"):
            metrics["config_files"] += 1
            metrics["dependencies"] += _manifest_count(path)
        if name.endswith((".yml", ".yaml")) and ".github" in path.parts:
            metrics["ci_files"] += 1
        if "Dockerfile" in name or name.endswith((".tf", ".tfvars")) or name in {"compose.yml", "compose.yaml", "docker-compose.yml"}:
            metrics["infra_files"] += 1
        if "service" in name.lower() and name.endswith((".yml", ".yaml")):
            metrics["service_files"] += 1
        if path.suffix.lower() in {".md", ".rst"}:
            metrics["doc_files"] += 1
        if path.name.startswith("test_") or path.name.endswith("_test.py"):
            metrics["test_files"] += 1
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        metrics["lines"] += text.count("\n") + (0 if text.endswith("\n") or not text else 1)
        if path.suffix == ".py":
            metrics["python_files"] += 1
            _python(text, metrics)
    return metrics


def _python(text: str, metrics: dict[str, int]) -> None:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            metrics["classes"] += 1
            if any(isinstance(base, ast.Name) and base.id in {"ABC", "Protocol"} for base in node.bases):
                metrics["abstract_classes"] += 1
            metrics["inheritance"] = max(metrics["inheritance"], _depth(node, tree))
            if "Factory" in node.name:
                metrics["factories"] += 1
            if "Plugin" in node.name:
                metrics["plugins"] += 1
            if any(isinstance(item, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "_instance" for target in item.targets) for item in node.body):
                metrics["singletons"] += 1
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            metrics["functions"] += 1
            metrics["complexity"] = max(metrics["complexity"], _complexity(node))
            metrics["cognitive"] = max(metrics["cognitive"], _complexity(node) + _nesting(node))
            if _passthrough(node):
                metrics["wrappers"] += 1
            if "Factory" in node.name:
                metrics["factories"] += 1


def _findings(root: Path, metrics: dict[str, int], limits: dict[str, int], purpose: str, scale: str, professional: bool, suppress: tuple[str, ...]) -> list[Finding]:
    checks = (
        ("dependencies", "dependencies", "Dependency count", "Review whether each direct dependency is used."),
        ("files", "files", "File count", "Check for generated or duplicated trees."),
        ("classes", "classes", "Class count", "See whether types exist only to forward a call."),
        ("inheritance", "inheritance", "Inheritance depth", "Prefer a flatter call path where a hierarchy only forwards work."),
        ("module_depth", "module_depth", "Module depth", "Flatten packages that exist only to hold one module."),
        ("complexity", "complexity", "Function complexity", "Split or simplify the largest function if it is doing unrelated work."),
        ("configuration", "config_files", "Configuration files", "Merge configuration that describes the same setting."),
        ("infrastructure", "infra_files", "Infrastructure definitions", "Compare the deployment estate with the stated scale."),
        ("abstractions", "abstract_classes", "Abstract types", "Keep an abstraction when a second implementation exists."),
        ("wrappers", "wrappers", "Pass-through functions", "Inline wrappers that only forward arguments."),
        ("services", "service_files", "Service definitions", "Compare the service count with the stated purpose."),
    )
    context = f" Purpose given: {purpose or 'not supplied'}. Scale given: {scale or 'not supplied'}."
    findings: list[Finding] = []
    for identifier, metric, title, suggestion in checks:
        measured = metrics[metric]
        limit = limits[identifier]
        if measured <= limit:
            continue
        satire = "" if professional else "The estate may have hired a committee for a task that wanted a function."
        findings.append(
            Finding(
                identifier=identifier,
                category=identifier,
                description=f"{title} is above the configured threshold.",
                severity="high" if measured > limit * 2 else "medium",
                confidence="medium" if purpose or scale else "low",
                evidence=f"Measured {measured}. This is a count, not a judgement that the design is wrong.",
                location=str(root),
                measured=str(measured),
                threshold=str(limit),
                explanation=f"The value exceeds the configured threshold of {limit}.{context} It is a heuristic, not proof the complexity is unnecessary.",
                simplification=suggestion,
                satire=satire,
            )
        )
    return [item for item in findings if not _suppressed(item, suppress)]


def _scores(metrics: dict[str, int], limits: dict[str, int]) -> dict[str, int]:
    scores: dict[str, int] = {}
    for name, limit in limits.items():
        metric = {"configuration": "config_files", "abstractions": "abstract_classes", "services": "service_files", "infrastructure": "infra_files"}.get(name, name)
        measured = metrics.get(metric, 0)
        scores[name] = max(0, min(100, round(measured / max(limit, 1) * 50)))
    return scores


def _suppressed(finding: Finding, suppress: tuple[str, ...]) -> bool:
    for rule in suppress:
        if rule in {finding.identifier, finding.category}:
            return True
        if finding.location and fnmatch.fnmatch(finding.location, rule):
            return True
    return False


def _manifest_count(path: Path) -> int:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return 0
    if path.name == "package.json":
        return text.count('"') // 4
    return sum(1 for line in text.splitlines() if line.strip() and not line.strip().startswith(("#", "//", "[")))


def _depth(node: ast.ClassDef, tree: ast.AST) -> int:
    classes = {item.name: item for item in ast.walk(tree) if isinstance(item, ast.ClassDef)}
    seen = {node.name}
    depth = 1
    current = node
    while True:
        parents = [base.id for base in current.bases if isinstance(base, ast.Name) and base.id in classes and base.id not in seen]
        if not parents:
            return depth
        seen.add(parents[0])
        current = classes[parents[0]]
        depth += 1


def _complexity(node: ast.AST) -> int:
    count = 1
    for child in ast.walk(node):
        if isinstance(child, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp, ast.Assert)):
            count += 1
        elif isinstance(child, ast.BoolOp):
            count += max(0, len(child.values) - 1)
    return count


def _nesting(node: ast.AST) -> int:
    deepest = 0

    def walk(item: ast.AST, depth: int) -> None:
        nonlocal deepest
        deepest = max(deepest, depth)
        child_depth = depth + 1 if isinstance(item, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try)) else depth
        for child in ast.iter_child_nodes(item):
            walk(child, child_depth)

    walk(node, 0)
    return deepest


def _passthrough(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    body = [item for item in node.body if not isinstance(item, ast.Expr) or not isinstance(item.value, ast.Constant)]
    return len(body) == 1 and isinstance(body[0], ast.Return) and isinstance(body[0].value, ast.Call)
