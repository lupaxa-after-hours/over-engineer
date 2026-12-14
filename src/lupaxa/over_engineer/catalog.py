"""Built-in styles, complexity levels, technologies, and extension points."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from .errors import ConfigError

Generator = Callable[..., object]


@dataclass(frozen=True)
class Level:
    """How far a solution is allowed to drift from the task."""

    name: str
    rank: int
    title: str
    summary: str
    services: int
    team: int
    months: int
    layers: int


@dataclass(frozen=True)
class Style:
    """A fashionable way to miss the point."""

    name: str
    summary: str
    technologies: tuple[str, ...]
    terms: tuple[str, ...]
    roles: tuple[str, ...]
    protocols: tuple[str, ...]
    deployment: str
    cost_factor: float
    redundant: bool
    contradictions: tuple[tuple[str, str], ...]


TECHNOLOGIES: dict[str, tuple[str, ...]] = {
    "language": ("Python", "Java", "Go", "TypeScript", "COBOL", "Rust"),
    "framework": ("Spring", "Django", "React", "Express", "A Custom Framework"),
    "database": ("PostgreSQL", "MongoDB", "DynamoDB", "Oracle", "etcd"),
    "cache": ("Redis", "Memcached", "A Second Redis"),
    "broker": ("Kafka", "RabbitMQ", "SQS", "A Custom Bus"),
    "containers": ("Docker", "containerd"),
    "orchestration": ("Kubernetes", "Nomad", "ECS"),
    "cloud": ("AWS", "Azure", "GCP", "A Private Cloud"),
    "gateway": ("Kong", "Apigee", "An Internal Gateway"),
    "mesh": ("Istio", "Linkerd"),
    "automation": ("Terraform", "Ansible", "Pulumi"),
    "cicd": ("GitHub Actions", "Jenkins", "A Release Train"),
    "monitoring": ("Prometheus", "Datadog", "A Status Spreadsheet"),
    "logging": ("Loki", "Elasticsearch", "Splunk"),
    "tracing": ("Jaeger", "OpenTelemetry"),
    "auth": ("Keycloak", "OAuth", "A Shared Password"),
    "config": ("Consul", "Spring Cloud Config", "Twelve YAML Files"),
    "ai": ("A Local Model", "A Hosted Model", "A Rules Engine Called AI"),
    "blockchain": ("A Private Ledger", "Tokenisation", "A Smart Contract"),
    "legacy": ("SOAP", "XML", "A Mainframe", "An FTP Drop"),
}

EXAMPLES: tuple[str, ...] = (
    "Count how many teas the office drinks",
    "Remind me to water one plant",
    "Add two numbers together",
    "Rename a single file",
    "Show today's date",
    "Keep a list of packed lunches",
)

SCOPE_CATEGORIES: tuple[str, ...] = (
    "internationalisation",
    "multi-tenancy",
    "scalability",
    "accessibility",
    "analytics",
    "artificial intelligence",
    "blockchain",
    "offline functionality",
    "backwards compatibility",
    "regulatory compliance",
    "enterprise integrations",
    "disaster recovery",
    "customisation",
    "mobile applications",
    "reporting dashboards",
)

DOCUMENT_KINDS: tuple[str, ...] = (
    "executive-summary",
    "business-case",
    "architecture",
    "rfp",
    "sow",
    "technical-requirements",
    "nfr",
    "governance",
    "sla",
    "readiness",
    "compliance",
    "stakeholder",
    "procurement",
    "agenda",
    "status",
    "review",
)

SERVICE_CATEGORIES: tuple[str, ...] = ("gateway", "domain", "orchestration", "adapter", "management", "monitoring")

CLASSIFICATIONS: tuple[tuple[int, str], ...] = (
    (15, "Sensibly engineered"),
    (30, "Mildly overengineered"),
    (50, "Unnecessarily complicated"),
    (70, "Enterprise-grade overengineering"),
    (85, "Critically overengineered"),
    (100, "Architecturally indefensible"),
)

DEFAULT_WEIGHTS: dict[str, int] = {
    "architectural": 12,
    "infrastructure": 10,
    "dependencies": 10,
    "abstraction": 10,
    "operations": 10,
    "staffing": 10,
    "financial": 12,
    "governance": 10,
    "scope": 8,
    "buzzwords": 8,
}

LEVELS: dict[str, Level] = {}
STYLES: dict[str, Style] = {}
GENERATORS: dict[str, Generator] = {}
ANALYSIS_RULES: dict[str, Generator] = {}
BUZZWORDS: dict[str, tuple[str, ...]] = {}


def register_level(level: Level) -> None:
    """Register a complexity profile under its name and rank."""
    LEVELS[level.name] = level
    LEVELS[str(level.rank)] = level


def register_style(style: Style) -> None:
    """Register or replace an architectural style."""
    if not style.name.strip():
        raise ConfigError("a style needs a name")
    STYLES[style.name] = style


def register_generator(name: str, generator: Generator) -> None:
    """Register a named generator. The built-in proposal uses these names."""
    if not name.strip():
        raise ConfigError("a generator needs a name")
    GENERATORS[name] = generator


def register_analysis_rule(name: str, rule: Generator) -> None:
    """Register an extra read-only analysis rule."""
    ANALYSIS_RULES[name] = rule


def level_named(name: str) -> Level:
    """Return a complexity profile by name or rank."""
    try:
        return LEVELS[name]
    except KeyError as exc:
        known = ", ".join(item.title for item in _unique_levels())
        raise ConfigError(f"unknown complexity level {name!r}. Known levels: {known}") from exc


def style_named(name: str) -> Style:
    """Return one architectural style."""
    try:
        return STYLES[name]
    except KeyError as exc:
        known = ", ".join(sorted(STYLES))
        raise ConfigError(f"unknown style {name!r}. Known styles: {known}") from exc


def _unique_levels() -> list[Level]:
    seen: list[Level] = []
    for level in LEVELS.values():
        if level not in seen:
            seen.append(level)
    return sorted(seen, key=lambda item: item.rank)


def _install() -> None:
    profiles = (
        Level("junior", 1, "Junior Developer", "Unnecessary classes, configuration, logging, and a thin abstraction.", 3, 3, 2, 2),
        Level("senior", 2, "Senior Developer", "Plugins, dependency injection, interfaces, an API, and persistence.", 5, 6, 4, 3),
        Level("architect", 3, "Enterprise Architect", "Microservices, queues, orchestration, distributed data, and governance.", 8, 12, 9, 5),
        Level("faang", 4, "FAANG Engineer", "Global scale, several regions, a mesh, tracing, and event sourcing.", 12, 24, 15, 7),
        Level("contractor", 5, "Government Contractor", "Procurement, vendors, committees, legacy bridges, and a multi-year programme.", 16, 40, 30, 9),
    )
    for profile in profiles:
        register_level(profile)
    styles = (
        Style(
            "enterprise",
            "Microservices, governance, and a formal architecture nobody can sketch from memory.",
            ("Java", "Spring", "PostgreSQL", "Kafka", "Kubernetes", "Kong", "Keycloak"),
            ("synergy", "capability", "domain"),
            ("Domain Architect", "Platform Owner"),
            ("gRPC", "REST"),
            "cloud",
            1.3,
            True,
            (),
        ),
        Style(
            "startup",
            "Disruption, a round of funding, and a technology that was fashionable this morning.",
            ("TypeScript", "React", "MongoDB", "Redis", "AWS"),
            ("disruption", "growth", "flywheel"),
            ("Founding Engineer", "Growth Lead"),
            ("REST", "GraphQL"),
            "cloud",
            1.1,
            True,
            (("MongoDB", "PostgreSQL"),),
        ),
        Style(
            "government",
            "Procurement, compliance, and a steering committee for the steering committee.",
            ("Java", "Oracle", "SOAP", "XML", "A Mainframe"),
            ("assurance", "programme", "obligation"),
            ("Procurement Lead", "Compliance Officer"),
            ("SOAP",),
            "on-premises",
            1.8,
            False,
            (("COBOL", "Kubernetes"),),
        ),
        Style(
            "legacy",
            "Mainframes, COBOL, SOAP, and XML that has outlived the problem.",
            ("COBOL", "SOAP", "XML", "A Mainframe", "An FTP Drop"),
            ("batch", "record", "interface"),
            ("Mainframe Custodian", "Integration Analyst"),
            ("SOAP", "FTP"),
            "on-premises",
            1.4,
            False,
            (("COBOL", "Kubernetes"),),
        ),
        Style(
            "cloud-native",
            "Kubernetes, containers, and a managed service for each line of the original task.",
            ("Go", "Docker", "Kubernetes", "PostgreSQL", "Redis", "Prometheus"),
            ("cluster", "workload", "platform"),
            ("Platform Engineer", "SRE"),
            ("gRPC",),
            "cloud",
            1.4,
            False,
            (),
        ),
        Style(
            "blockchain",
            "Decentralisation, a ledger, and a token for something that is not scarce.",
            ("Rust", "A Private Ledger", "Tokenisation", "A Smart Contract"),
            ("token", "ledger", "consensus"),
            ("Protocol Steward", "Token Economist"),
            ("A Custom Bus",),
            "multi-cloud",
            1.6,
            True,
            (("A Private Ledger", "PostgreSQL"),),
        ),
        Style(
            "ai-first",
            "A model in front of a problem that was already deterministic.",
            ("Python", "A Rules Engine Called AI", "A Hosted Model", "PostgreSQL"),
            ("model", "insight", "prediction"),
            ("Prompt Architect", "Model Steward"),
            ("REST",),
            "cloud",
            1.5,
            True,
            (("A Rules Engine Called AI", "Python"),),
        ),
        Style(
            "consultancy",
            "A discovery phase, a workshop, and a recommendation that costs more than the work.",
            ("A Custom Framework", "PowerPoint", "PostgreSQL"),
            ("engagement", "workshop", "outcome"),
            ("Engagement Partner", "Workshop Facilitator"),
            ("Slide",),
            "hybrid",
            1.7,
            False,
            (),
        ),
        Style(
            "open-source",
            "An impressive dependency tree and an abstraction over the abstraction.",
            ("Python", "Django", "Redis", "PostgreSQL", "Docker"),
            ("community", "extension", "plugin"),
            ("Maintainer", "Release Manager"),
            ("REST",),
            "cloud",
            1.0,
            True,
            (),
        ),
        Style(
            "academic",
            "A theory, a proof sketch, and no plan to ship the original task.",
            ("Rust", "A Custom Framework", "etcd"),
            ("formalism", "theorem", "model"),
            ("Research Fellow", "Notation Editor"),
            ("A Custom Bus",),
            "on-premises",
            1.2,
            False,
            (),
        ),
        Style(
            "serverless",
            "One function per conditional, plus the platform required to explain them.",
            ("TypeScript", "AWS", "DynamoDB", "SQS"),
            ("function", "event", "invocation"),
            ("Function Owner", "Billing Analyst"),
            ("Event",),
            "cloud",
            1.3,
            True,
            (),
        ),
        Style(
            "agile",
            "Ceremonies, a delivery framework, and a board that is larger than the task.",
            ("Java", "Jenkins", "A Release Train", "PostgreSQL"),
            ("squad", "ceremony", "increment"),
            ("Scrum Master", "Release Train Engineer"),
            ("REST",),
            "hybrid",
            1.3,
            False,
            (),
        ),
        Style(
            "devops",
            "An automation estate that is harder to operate than the original task.",
            ("Go", "Terraform", "Ansible", "Kubernetes", "GitHub Actions", "Prometheus"),
            ("pipeline", "platform", "control"),
            ("Platform Engineer", "Pipeline Owner"),
            ("gRPC",),
            "cloud",
            1.4,
            False,
            (),
        ),
        Style(
            "security",
            "Controls, reviews, and a threat model for an operation that prints a number.",
            ("Java", "Keycloak", "OAuth", "PostgreSQL", "Splunk"),
            ("control", "assurance", "boundary"),
            ("Security Architect", "Control Owner"),
            ("mTLS",),
            "hybrid",
            1.5,
            False,
            (("A Shared Password", "Keycloak"),),
        ),
    )
    for style in styles:
        register_style(style)
    BUZZWORDS["enterprise"] = ("leverage", "operationalise", "north star", "value stream", "single pane")
    BUZZWORDS["startup"] = ("10x", "blitzscale", "flywheel", "category defining", "default alive")
    BUZZWORDS["government"] = ("assurance", "senior responsible owner", "outline business case", "gateway review")
    BUZZWORDS["legacy"] = ("proven", "strategic", "wrapper", "coexistence", "bridge")
    BUZZWORDS["cloud-native"] = ("declarative", "ephemeral", "control plane", "golden path")
    BUZZWORDS["blockchain"] = ("trustless", "on-chain", "tokenised", "consensus")
    BUZZWORDS["ai-first"] = ("intelligent", "predictive", "copilot", "human in the loop")
    BUZZWORDS["consultancy"] = ("discovery", "as-is", "to-be", "quick win", "target operating model")
    BUZZWORDS["open-source"] = ("composable", "plugin", "ecosystem", "upstream")
    BUZZWORDS["academic"] = ("formal", "isomorphic", "tractable", "notation")
    BUZZWORDS["serverless"] = ("event driven", "pay per invocation", "function granularity")
    BUZZWORDS["agile"] = ("sprint", "increment", "ceremony", "velocity", "alignment")
    BUZZWORDS["devops"] = ("shift left", "paved road", "toil", "platform as a product")
    BUZZWORDS["security"] = ("zero trust", "control objective", "threat model", "least privilege")


_install()
