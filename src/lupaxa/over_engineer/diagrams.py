"""Diagrams drawn from the same services and infrastructure as the proposal."""

from __future__ import annotations

import shutil
import subprocess

from .errors import UsageError
from .model import Proposal

_DIRECTIONS = {"TB": "TB", "LR": "LR", "BT": "BT", "RL": "RL"}
_DOT_RANK = {"TB": "TB", "BT": "BT", "LR": "LR", "RL": "RL"}


def render_diagram(proposal: Proposal, fmt: str = "mermaid", *, direction: str = "TB", detail: str = "medium") -> str:
    """Render the proposal as Mermaid, DOT, PlantUML, or plain text."""
    if direction not in _DIRECTIONS:
        raise UsageError(f"unknown diagram direction {direction!r}")
    if detail not in {"low", "medium", "high"}:
        raise UsageError(f"unknown diagram detail {detail!r}")
    kind = fmt.lower()
    if kind == "mermaid":
        return _mermaid(proposal, direction, detail)
    if kind == "dot":
        return _dot(proposal, direction, detail)
    if kind == "plantuml":
        return _plantuml(proposal, direction, detail)
    if kind == "text":
        return _text(proposal, detail)
    raise UsageError(f"unknown diagram format {fmt!r}")


def render_image(proposal: Proposal, fmt: str, image: str) -> bytes:
    """Render SVG or PNG when a local diagram tool is installed."""
    kind = image.lower()
    if kind not in {"svg", "png"}:
        raise UsageError("image output must be svg or png")
    source_format = "dot" if fmt.lower() == "dot" else "mermaid"
    tool = "dot" if source_format == "dot" else "mmdc"
    executable = shutil.which(tool)
    if executable is None:
        raise UsageError(f"{tool} is not installed, so {kind.upper()} rendering is unavailable")
    source = render_diagram(proposal, source_format)
    arguments = [executable, f"-T{kind}"] if tool == "dot" else [executable, "-i", "-", "-e", kind]
    completed = subprocess.run(arguments, input=source.encode(), capture_output=True, check=False)
    if completed.returncode != 0:
        detail = completed.stderr.decode(errors="replace").strip()
        raise UsageError(detail or f"{tool} failed")
    return completed.stdout


def _nodes(proposal: Proposal, detail: str) -> list[tuple[str, str]]:
    nodes = [(actor, "actor") for actor in proposal.problem.actors]
    nodes.extend((service.name, service.category) for service in proposal.services)
    if detail != "low":
        nodes.extend((item.name, item.kind) for item in proposal.infrastructure if item.kind in {"database", "queue", "monitoring", "api gateway"})
    if detail == "high":
        nodes.extend((item.name, item.kind) for item in proposal.infrastructure if item.kind == "environment")
    return nodes


def _edges(proposal: Proposal, detail: str) -> list[tuple[str, str]]:
    edges = [(proposal.problem.actors[0], proposal.services[0].name)]
    for service in proposal.services:
        edges.extend((name, service.name) for name in service.dependencies)
    if detail != "low":
        for item in proposal.infrastructure:
            edges.extend((item.name, name) for name in item.relates_to)
    return edges


def _mermaid(proposal: Proposal, direction: str, detail: str) -> str:
    lines = [f"flowchart {direction}", f"  %% {proposal.names.project}"]
    for name, kind in _nodes(proposal, detail):
        lines.append(f"  {_ident(name)}[{_label(name)}]")
        if kind == "actor":
            lines.append(f"  {_ident(name)}@{kind}")
    for left, right in _edges(proposal, detail):
        lines.append(f"  {_ident(left)} --> {_ident(right)}")
    return "\n".join(lines)


def _dot(proposal: Proposal, direction: str, detail: str) -> str:
    lines = ["digraph proposal {", f"  rankdir={_DOT_RANK[direction]};", f"  label={_quote(proposal.names.project)};"]
    for name, _kind in _nodes(proposal, detail):
        lines.append(f"  {_ident(name)} [label={_quote(name)}];")
    for left, right in _edges(proposal, detail):
        lines.append(f"  {_ident(left)} -> {_ident(right)};")
    lines.append("}")
    return "\n".join(lines)


def _plantuml(proposal: Proposal, direction: str, detail: str) -> str:
    lines = ["@startuml", f"title {proposal.names.project}", f"{'left to right direction' if direction == 'LR' else 'top to bottom direction'}"]
    for name, _kind in _nodes(proposal, detail):
        lines.append(f'component "{name}" as {_ident(name)}')
    for left, right in _edges(proposal, detail):
        lines.append(f"{_ident(left)} --> {_ident(right)}")
    lines.append("@enduml")
    return "\n".join(lines)


def _text(proposal: Proposal, detail: str) -> str:
    lines = [proposal.names.project, ""]
    for name, kind in _nodes(proposal, detail):
        lines.append(f"[{kind}] {name}")
    lines.append("")
    for left, right in _edges(proposal, detail):
        lines.append(f"{left} -> {right}")
    return "\n".join(lines)


def _ident(name: str) -> str:
    cleaned = "".join(character if character.isalnum() else "_" for character in name)
    return cleaned or "node"


def _label(name: str) -> str:
    return name.replace('"', "'")


def _quote(name: str) -> str:
    return '"' + name.replace('"', "'") + '"'
