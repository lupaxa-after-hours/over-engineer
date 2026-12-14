"""Human and machine renderings. Machine output is data, not decorated text."""

from __future__ import annotations

import csv
import html
import io
import json
from typing import cast

from .config import dumps_yaml
from .model import DISCLAIMER, Analysis, Proposal

_SYMBOLS = {"GBP": "£", "USD": "$", "EUR": "€", "AUD": "A$"}


def format_money(amount: int, currency: str) -> str:
    """Format a fictional amount in the requested currency."""
    symbol = _SYMBOLS.get(currency, f"{currency} ")
    return f"{symbol}{amount:,}"


def render(value: Proposal | Analysis | dict[str, object], fmt: str, *, colour: bool = False) -> str:
    """Render a proposal, an analysis, or a plain result."""
    kind = fmt.lower()
    if kind not in {"text", "json", "yaml", "markdown", "html", "csv"}:
        raise ValueError(f"unsupported format {fmt}")
    if kind == "json":
        return json.dumps(_data(value), indent=2, sort_keys=True) + "\n"
    if kind == "yaml":
        return dumps_yaml(_data(value))
    if kind == "csv":
        return _csv(value)
    if kind == "html":
        return _html(value)
    if kind == "markdown":
        return _markdown(value)
    return _text(value, colour)


def _data(value: Proposal | Analysis | dict[str, object]) -> dict[str, object]:
    if isinstance(value, (Proposal, Analysis)):
        return cast(dict[str, object], value.to_dict())
    return value


def _text(value: Proposal | Analysis | dict[str, object], colour: bool) -> str:
    if isinstance(value, Proposal):
        return _proposal_text(value, colour)
    if isinstance(value, Analysis):
        return _analysis_text(value, colour)
    lines = [json.dumps(value, indent=2)]
    return "\n".join(lines) + "\n"


def _proposal_text(proposal: Proposal, colour: bool) -> str:
    money = proposal.estimates
    sections = [
        _heading(proposal.names.project, colour),
        proposal.disclaimer,
        "",
        f"{proposal.names.slogan}",
        f"Acronym: {proposal.names.acronym}    Codename: {proposal.names.codename}    Version: {proposal.names.version}",
        f"Level: {proposal.level}    Styles: {', '.join(proposal.styles)}",
        "",
        _heading("Problem", colour),
        proposal.problem.text,
        "",
        _heading("Executive Summary", colour),
        proposal.executive_summary,
        "",
        _heading("Architecture", colour),
        proposal.architecture,
        proposal.justification,
        "",
        _heading("Services", colour),
        *[f"  {service.name} ({service.category}) -> {', '.join(service.dependencies) or 'nothing'}" for service in proposal.services],
        "",
        _heading("Estimates (fictional)", colour),
        f"  Duration: {money.total_months} months",
        f"  Total cost of ownership: {format_money(money.total_cost_of_ownership, money.currency)}",
        f"  Monthly operations: {format_money(money.monthly_operational, money.currency)}",
        "",
        _heading("Score", colour),
        f"  {proposal.score.overall}/100  {proposal.score.classification}",
        f"  People doing the original task: {proposal.direct_contributors}",
        "",
        _heading("Recommendation", colour),
        proposal.recommendation,
    ]
    if proposal.contradictions:
        sections.extend(["", _heading("Contradictions", colour), *[f"  {item}" for item in proposal.contradictions]])
    return "\n".join(sections) + "\n"


def _analysis_text(analysis: Analysis, colour: bool) -> str:
    lines = [_heading(f"Analysis of {analysis.path}", colour), analysis.disclaimer, "", f"Heuristic score: {analysis.overall}/100 ({analysis.confidence} confidence)"]
    lines.extend(f"  {name}: {value}" for name, value in sorted(analysis.metrics.items()) if value)
    if analysis.findings:
        lines.extend(["", _heading("Findings", colour)])
        for finding in analysis.findings:
            lines.append(f"  {finding.identifier}: {finding.description} measured {finding.measured} against {finding.threshold}")
            if finding.satire:
                lines.append(f"    {finding.satire}")
    else:
        lines.append("No configured threshold was exceeded.")
    return "\n".join(lines) + "\n"


def _markdown(value: Proposal | Analysis | dict[str, object]) -> str:
    if isinstance(value, Proposal):
        rows = "\n".join(f"| {service.name} | {service.category} | {', '.join(service.dependencies) or '—'} |" for service in value.services)
        return f"# {value.names.project}\n\n> {DISCLAIMER}\n\n{value.executive_summary}\n\n| Service | Category | Depends on |\n| --- | --- | --- |\n{rows}\n"
    return "```json\n" + json.dumps(_data(value), indent=2) + "\n```\n"


def _html(value: Proposal | Analysis | dict[str, object]) -> str:
    if isinstance(value, Proposal):
        title = html.escape(value.names.project)
        body = html.escape(value.executive_summary)
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title></head><body><h1>{title}</h1><p>{html.escape(DISCLAIMER)}</p><p>{body}</p></body></html>\n'
    payload = html.escape(json.dumps(_data(value), indent=2))
    return f"<!DOCTYPE html><html><body><pre>{payload}</pre></body></html>\n"


def _csv(value: Proposal | Analysis | dict[str, object]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    if isinstance(value, Proposal):
        writer.writerow(["fictional", "name", "category", "dependencies", "protocol"])
        for service in value.services:
            writer.writerow(["yes", service.name, service.category, ";".join(service.dependencies), service.protocol])
    elif isinstance(value, Analysis):
        writer.writerow(["identifier", "measured", "threshold", "severity", "confidence"])
        for finding in value.findings:
            writer.writerow([finding.identifier, finding.measured, finding.threshold, finding.severity, finding.confidence])
    else:
        writer.writerow(["key", "value"])
        for key, item in value.items():
            writer.writerow([key, json.dumps(item)])
    return buffer.getvalue()


def _heading(text: str, colour: bool) -> str:
    if not colour:
        return text
    return f"\033[36m{text}\033[0m"
