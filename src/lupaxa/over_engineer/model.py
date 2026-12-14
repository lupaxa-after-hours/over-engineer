"""Structured proposals and analysis results. Every generated figure is satire."""

from __future__ import annotations

import dataclasses
import types
from dataclasses import dataclass
from typing import Any, Union, cast, get_args, get_origin, get_type_hints

from .errors import ConfigError

DISCLAIMER = "All architectures, costs, staffing plans, and schedules in this output are fictional satire. They are not professional recommendations."


@dataclass
class Problem:
    """Terms extracted from a free-text problem."""

    text: str
    actions: list[str]
    objects: list[str]
    resources: list[str]
    domain_terms: list[str]
    actors: list[str]
    inputs: list[str]
    outputs: list[str]
    classified: bool


@dataclass
class Names:
    """The many names one small problem acquires."""

    project: str
    product: str
    programme: str
    platform: str
    acronym: str
    slogan: str
    codename: str
    version: str


@dataclass
class Service:
    """One unnecessarily specific microservice."""

    name: str
    category: str
    description: str
    responsibility: str
    inputs: list[str]
    outputs: list[str]
    dependencies: list[str]
    technologies: list[str]
    protocol: str
    storage: str
    scaling: str
    availability: str
    deployment: str


@dataclass
class Technology:
    """A chosen technology and the excuse for choosing it."""

    name: str
    category: str
    justification: str
    redundant: bool
    contradictory: bool


@dataclass
class Infrastructure:
    """A counted piece of the fictional estate."""

    kind: str
    name: str
    count: int
    environment: str
    relates_to: list[str]


@dataclass
class Estimates:
    """Fictional money and time. Totals are the sum of their parts."""

    currency: str
    discovery_months: int
    testing_months: int
    procurement_months: int
    deployment_months: int
    implementation_months: int
    total_months: int
    development_budget: int
    infrastructure_budget: int
    consultancy_budget: int
    licensing: int
    staffing_cost: int
    monthly_operational: int
    annual_operational: int
    contingency: int
    maintenance: int
    total_cost_of_ownership: int
    fictional: bool = True


@dataclass
class Member:
    """One row of the fictional organisation chart."""

    title: str
    responsibility: str
    headcount: int
    annual_cost: int
    department: str
    reports_to: str
    does_the_original_task: bool


@dataclass
class Phase:
    """A delivery phase whose months belong to the project total."""

    name: str
    months: int
    depends_on: list[str]


@dataclass
class ScopeItem:
    """An additional requirement nobody asked for."""

    category: str
    requirement: str
    original: bool


@dataclass
class Risk:
    """A row in the fictional risk register."""

    identifier: str
    title: str
    description: str
    category: str
    probability: int
    impact: int
    severity: int
    mitigation: str
    owner: str
    residual: int


@dataclass
class DebtItem:
    """Technical debt recorded before implementation starts."""

    identifier: str
    description: str
    category: str
    cause: str
    effort_days: int
    priority: str
    team: str
    postponement: str


@dataclass
class Decision:
    """A satirical architecture decision record."""

    identifier: str
    title: str
    status: str
    context: str
    decision: str
    justification: str
    alternatives: list[str]
    rejected_because: list[str]
    consequences: str
    added_complexity: str


@dataclass
class Document:
    """One optional corporate document."""

    kind: str
    title: str
    body: str


@dataclass
class Score:
    """Component scores and the band they fall into."""

    components: dict[str, int]
    weights: dict[str, int]
    overall: int
    classification: str
    necessary_lines: int
    proposed_lines: int
    complexity_multiplier: float
    cost_multiplier: float
    time_multiplier: float
    business_value: str
    unnecessary_dependencies: int
    unnecessary_layers: int
    fictional: bool


@dataclass
class Proposal:
    """A complete satirical solution for one problem."""

    disclaimer: str
    fictional: bool
    problem: Problem
    names: Names
    executive_summary: str
    proposed_solution: str
    architecture: str
    justification: str
    services: list[Service]
    technologies: list[Technology]
    infrastructure: list[Infrastructure]
    deployment: str
    data_storage: str
    integrations: str
    security: str
    monitoring: str
    scalability: str
    availability: str
    staffing_summary: str
    team: list[Member]
    direct_contributors: int
    estimates: Estimates
    phases: list[Phase]
    scope: list[ScopeItem]
    risks: list[Risk]
    debt: list[DebtItem]
    debt_days: int
    decisions: list[Decision]
    documents: list[Document]
    recommendation: str
    score: Score
    contradictions: list[str]
    styles: list[str]
    level: str

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-ready dictionary."""
        return _jsonify(dataclasses.asdict(self))

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Proposal:
        """Rebuild a proposal from :meth:`to_dict` output."""
        return cast(Proposal, structure(cls, data))


@dataclass
class Finding:
    """One analysis observation. Measurement and commentary are separate."""

    identifier: str
    category: str
    description: str
    severity: str
    confidence: str
    evidence: str
    location: str
    measured: str
    threshold: str
    explanation: str
    simplification: str
    satire: str


@dataclass
class Analysis:
    """A read-only look at an existing project."""

    path: str
    purpose: str
    professional: bool
    metrics: dict[str, int]
    scores: dict[str, int]
    overall: int
    confidence: str
    limitations: list[str]
    findings: list[Finding]
    disclaimer: str

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-ready dictionary."""
        return _jsonify(dataclasses.asdict(self))

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Analysis:
        """Rebuild an analysis from :meth:`to_dict` output."""
        return cast(Analysis, structure(cls, data))


def structure(cls: type[Any], data: dict[str, Any]) -> Any:
    """Build a dataclass from a plain dictionary."""
    if not isinstance(data, dict):
        raise ConfigError(f"{cls.__name__} must be an object")
    hints = get_type_hints(cls)
    missing = [name for name in hints if name not in data]
    if missing:
        raise ConfigError(f"{cls.__name__} is missing {', '.join(missing)}")
    extra = [name for name in data if name not in hints]
    if extra:
        raise ConfigError(f"{cls.__name__} has unknown fields {', '.join(extra)}")
    return cls(**{name: _coerce(hints[name], data[name]) for name in hints})


def _coerce(hint: Any, value: Any) -> Any:
    origin = get_origin(hint)
    if origin is list:
        inner = get_args(hint)[0]
        if not isinstance(value, list):
            raise ConfigError("expected a list")
        return [_coerce(inner, item) for item in value]
    if origin is dict:
        key_type, val_type = get_args(hint)
        if not isinstance(value, dict):
            raise ConfigError("expected an object")
        return {_coerce(key_type, key): _coerce(val_type, item) for key, item in value.items()}
    if origin is tuple:
        inner = get_args(hint)[0]
        if not isinstance(value, list):
            raise ConfigError("expected a list")
        return tuple(_coerce(inner, item) for item in value)
    if origin in {types.UnionType, Union}:
        args = get_args(hint)
        if value is None and type(None) in args:
            return None
        inner = next(arg for arg in args if arg is not type(None))
        return _coerce(inner, value)
    if isinstance(hint, type) and dataclasses.is_dataclass(hint):
        return structure(cast(type[Any], hint), value)
    return value


def _jsonify(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _jsonify(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonify(item) for item in value]
    return value
