"""Build a proposal whose parts agree with each other, and disagree with the task."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from .catalog import BUZZWORDS, CLASSIFICATIONS, DEFAULT_WEIGHTS, DOCUMENT_KINDS, LEVELS, SCOPE_CATEGORIES, SERVICE_CATEGORIES, TECHNOLOGIES, Level, level_named, register_generator, style_named
from .errors import ConfigError, UsageError
from .interpret import interpret
from .model import DISCLAIMER, DebtItem, Decision, Document, Estimates, Infrastructure, Member, Names, Phase, Problem, Proposal, Risk, ScopeItem, Score, Service, Technology

_NAMING = {
    "platform": "Platform",
    "framework": "Framework",
    "service": "Service",
    "ecosystem": "Ecosystem",
    "initiative": "Initiative",
    "programme": "Programme",
    "transformation": "Transformation",
}
_DEFAULT_NAMING = {
    "government": "programme",
    "cloud-native": "platform",
    "academic": "framework",
    "serverless": "service",
    "open-source": "ecosystem",
    "consultancy": "initiative",
    "legacy": "programme",
}
_ROLES = {"gateway": "Gateway", "domain": "Capability", "orchestration": "Orchestrator", "adapter": "Adapter", "management": "Control Plane", "monitoring": "Observatory"}
_CONTRACT = ("partner", "facilitator", "consultant", "economist")


@dataclass
class Request:
    """What the caller asked the programme to inflate."""

    problem: str
    level: str = "3"
    styles: tuple[str, ...] = ("enterprise",)
    seed: int | None = None
    service_count: int | None = None
    team_size: int | None = None
    creep: int = 2
    creep_count: int | None = None
    buzzword_density: int = 2
    currency: str = "GBP"
    required_technologies: tuple[str, ...] = ()
    excluded_technologies: tuple[str, ...] = ()
    required_categories: tuple[str, ...] = ()
    excluded_categories: tuple[str, ...] = ()
    documents: tuple[str, ...] = ()
    complete: bool = False
    salary: int = 95_000
    consultancy_day: int = 1_800
    infra_unit: int = 400
    naming: str = ""
    risk_count: int | None = None
    weights: dict[str, int] = field(default_factory=dict)
    buzzwords: tuple[str, ...] = ()


def generate(request: Request, rng: random.Random | None = None) -> Proposal:
    """Generate one satirical proposal. The same seed repeats the same proposal."""
    level = level_named(request.level)
    styles = tuple(style_named(name) for name in request.styles) or (style_named("enterprise"),)
    _check_request(request)
    generator = rng if rng is not None else random.Random(request.seed)
    problem = interpret(request.problem)
    names = name_project(problem, styles[0], request.naming, level.rank, generator)
    services = generate_services(problem, styles, level.rank, request.service_count, request.required_categories, request.excluded_categories, generator)
    technologies, contradictions = select_technologies(styles, level.rank, request.required_technologies, request.excluded_technologies, generator)
    _assign_service_technology(services, technologies, styles, generator)
    infrastructure = generate_infrastructure(services, styles, level.rank, names.platform)
    estimates_months = _months(level.months, styles)
    phases = generate_phases(estimates_months, styles, level.rank)
    team = generate_team(problem, styles, level.rank, request.team_size, request.salary, names.project, generator)
    estimates = estimate_budget(request, level.rank, services, infrastructure, team, phases, styles)
    scope = generate_scope(problem, level.rank, request.creep, request.creep_count, generator)
    risks = generate_risks(problem, services, team, request.risk_count or max(3, level.rank + 1), generator)
    debt = generate_debt(services, technologies, level.rank, generator)
    decisions = generate_decisions(problem, names, services, technologies, generator)
    documents = generate_documents(request, names, problem, estimates, services)
    score = score_proposal(services, infrastructure, technologies, team, estimates, scope, documents, level.layers, request.buzzword_density, request.weights, len(problem.objects))
    buzz = _buzz(styles, request.buzzword_density, request.buzzwords, generator)
    architecture = _architecture_text(names, services, infrastructure)
    proposal = Proposal(
        disclaimer=DISCLAIMER,
        fictional=True,
        problem=problem,
        names=names,
        executive_summary=_summary(names, problem, level.title, buzz),
        proposed_solution=f"Replace “{problem.text}” with {names.project} ({names.acronym}), version {names.version}.",
        architecture=architecture,
        justification=_justification(names, technologies, buzz, problem),
        services=services,
        technologies=technologies,
        infrastructure=infrastructure,
        deployment=_deployment(styles, infrastructure),
        data_storage=_storage_text(services, technologies),
        integrations=f"Integrate {', '.join(problem.actors)} through {services[0].name}. Inputs are {problem.inputs[0]}.",
        security=_security(level.rank, styles),
        monitoring=f"{_named(services, 'monitoring')} watches the estate. The original task remains unmeasured.",
        scalability=f"Designed for {max(level.rank, 1) * 10} regions of demand and one actual {problem.objects[0]}.",
        availability=_availability(level.rank),
        staffing_summary=_staffing_summary(team),
        team=team,
        direct_contributors=sum(member.headcount for member in team if member.does_the_original_task),
        estimates=estimates,
        phases=phases,
        scope=scope,
        risks=risks,
        debt=debt,
        debt_days=sum(item.effort_days for item in debt),
        decisions=decisions,
        documents=documents,
        recommendation=f"The committee recommends funding {names.programme}. A smaller recommendation, doing the original task, was noted and declined.",
        score=score,
        contradictions=contradictions,
        styles=[style.name for style in styles],
        level=level.title,
    )
    return proposal


def name_project(problem: Problem, style: object, naming: str, rank: int, rng: random.Random) -> Names:
    """Name the project, the programme, the platform, and the animal they hide it behind."""
    style_name = getattr(style, "name", "enterprise")
    kind = naming or _DEFAULT_NAMING.get(style_name, "platform")
    if kind not in _NAMING:
        raise UsageError(f"unknown naming style {kind!r}")
    term = problem.domain_terms[0].replace("-", " ").replace("_", " ").title()
    noun = _NAMING[kind]
    adjective = rng.choice(("Strategic", "Unified", "Digital", "Enterprise", "Adaptive"))
    project = f"{adjective} {term} {noun}"
    acronym = "".join(word[0] for word in project.split() if word.lower() not in {"of", "the", "and"})
    animal = rng.choice(("Badger", "Heron", "Otter", "Kestrel", "Newt"))
    return Names(
        project=project,
        product=f"{term} {noun}",
        programme=f"{term} Transformation Programme",
        platform=f"{term} Platform",
        acronym=acronym,
        slogan=f"{term}. {noun} not included in the original request.",
        codename=f"{animal} {term}",
        version=f"{rank}.{rng.randint(0, 9)}.{rng.randint(0, 20)}",
    )


def generate_services(problem: Problem, styles: tuple[object, ...], rank: int, count: int | None, required: tuple[str, ...], excluded: tuple[str, ...], rng: random.Random) -> list[Service]:
    """Generate services whose dependencies only name services in this list."""
    unknown = [name for name in (*required, *excluded) if name not in SERVICE_CATEGORIES]
    if unknown:
        raise UsageError(f"unknown service category {unknown[0]!r}")
    blocked = set(excluded)
    wanted = [name for name in required if name not in blocked]
    rotation = [name for name in SERVICE_CATEGORIES if name not in blocked]
    if not rotation:
        raise UsageError("every service category was excluded")
    target = count if count is not None else max(_profile(rank).services, len(wanted), 1)
    categories: list[str] = []
    for name in wanted:
        categories.append(name)
    while len(categories) < target:
        categories.append(rotation[len(categories) % len(rotation)])
    protocols = [protocol for style in styles for protocol in getattr(style, "protocols", ("REST",))]
    used: set[str] = set()
    services: list[Service] = []
    for index, category in enumerate(categories):
        obj = problem.objects[index % len(problem.objects)]
        name = _unique(f"{obj.replace('-', ' ').title()} {_ROLES[category]}", used)
        previous = [item.name for item in services]
        dependencies = [] if not previous else [previous[0]] if category != "gateway" else []
        if category not in {"gateway", "monitoring"} and len(previous) > 2 and rng.random() > 0.5:
            dependencies = list(dict.fromkeys([*dependencies, rng.choice(previous)]))
        services.append(
            Service(
                name=name,
                category=category,
                description=f"Owns a slice of {obj} so the original task can be discussed as a platform.",
                responsibility=f"Accept {problem.inputs[0]} and emit {problem.outputs[0]}.",
                inputs=list(problem.inputs),
                outputs=list(problem.outputs),
                dependencies=dependencies,
                technologies=[],
                protocol=protocols[index % len(protocols)],
                storage="none" if category in {"gateway", "monitoring"} else f"{obj} store",
                scaling=f"{rank} replicas, consulted before either is needed",
                availability=f"{99 + min(rank, 1)}.{rank}%" if rank < 5 else "99.99%, contractually",
                deployment="its own pipeline",
            )
        )
    missing = [name for name in wanted if name not in {item.category for item in services}]
    if missing:
        raise UsageError(f"could not include service category {missing[0]}")
    return services


def select_technologies(styles: tuple[object, ...], rank: int, required: tuple[str, ...], excluded: tuple[str, ...], rng: random.Random) -> tuple[list[Technology], list[str]]:
    """Pick a stack, honour require and exclude, and flag jokes that contradict."""
    overlap = sorted(set(required) & set(excluded))
    if overlap:
        raise UsageError(f"{overlap[0]} cannot be both required and excluded")
    chosen: list[str] = []
    for style in styles:
        chosen.extend(getattr(style, "technologies", ()))
    for category in list(TECHNOLOGIES)[: rank + 2]:
        options = [name for name in TECHNOLOGIES[category] if name not in excluded and name not in chosen]
        if options:
            chosen.append(rng.choice(options))
    chosen.extend(required)
    selected: list[str] = []
    for name in chosen:
        if name in excluded or name in selected:
            continue
        selected.append(name)
    contradictions: list[str] = []
    flagged: set[str] = set()
    redundant: set[str] = set()
    for style in styles:
        for left, right in getattr(style, "contradictions", ()):
            if left in selected and right not in selected and right not in excluded:
                selected.append(right)
            if left in selected and right in selected:
                contradictions.append(f"{left} alongside {right} is deliberate satire, not an engineering recommendation.")
                flagged.update((left, right))
        if getattr(style, "redundant", False):
            spare = [name for name in TECHNOLOGIES["database"] if name not in selected and name not in excluded]
            if spare:
                extra = rng.choice(spare)
                selected.append(extra)
                redundant.add(extra)
    technologies = [
        Technology(
            name=name,
            category=_category(name),
            justification=f"{name} was selected because the programme needed more {_category(name)}.",
            redundant=name in redundant,
            contradictory=name in flagged,
        )
        for name in selected
    ]
    return technologies, contradictions


def generate_infrastructure(services: list[Service], styles: tuple[object, ...], rank: int, platform: str) -> list[Infrastructure]:
    """Count clusters, data stores, and environments from the services already chosen."""
    deployment = getattr(styles[0], "deployment", "cloud")
    regions = 1 if rank < 4 else min(3, rank - 1)
    if deployment == "multi-cloud":
        regions = max(regions, 2)
    environments = ["development", "testing", "staging", "production"]
    if rank >= 3:
        environments.append("disaster recovery")
    items = [
        Infrastructure("cluster", f"{platform} cluster", max(1, rank - 1), "production", [services[0].name]),
        Infrastructure("database", "primary data", max(1, len(services) // 3), "production", [item.name for item in services if item.storage != "none"][:3]),
        Infrastructure("cache", "shared cache", 1 if rank >= 2 else 0, "production", []),
        Infrastructure("queue", "message queue", 1 if rank >= 2 else 0, "production", [item.name for item in services if item.category == "orchestration"][:1]),
        Infrastructure("topic", "domain topic", 1 if rank >= 3 else 0, "production", []),
        Infrastructure("load balancer", "entry load balancer", 1, "production", [services[0].name]),
        Infrastructure("api gateway", "edge gateway", 1, "production", [services[0].name]),
        Infrastructure("storage", "object storage", 1, "production", []),
        Infrastructure("network", f"{deployment} network", regions, "production", []),
        Infrastructure("region", f"{deployment} region", regions, "production", []),
        Infrastructure("zone", "availability zone", max(1, regions), "production", []),
        Infrastructure("monitoring", "monitoring stack", 1, "production", [item.name for item in services if item.category == "monitoring"][:1]),
        Infrastructure("function", "serverless function", len(services) if any(getattr(style, "name", "") == "serverless" for style in styles) else 0, "production", []),
        Infrastructure("virtual machine", "virtual machine", 2 if deployment == "on-premises" else 0, "production", []),
    ]
    items = [item for item in items if item.count > 0]
    items.extend(Infrastructure("environment", name, 1, name, []) for name in environments)
    return items


def generate_team(problem: Problem, styles: tuple[object, ...], rank: int, size: int | None, salary: int, project: str, rng: random.Random) -> list[Member]:
    """Staff the programme. Almost nobody is assigned to the original task."""
    target = size if size is not None else _profile(rank).team
    titles = ["Transformation Lead"]
    for style in styles:
        titles.extend(getattr(style, "roles", ()))
    term = problem.domain_terms[0].replace("-", " ").title()
    titles.extend((f"{term} Architect", f"{term} Engineer", "Governance Specialist", "Product Owner"))
    unique = list(dict.fromkeys(titles))
    while len(unique) < min(target, 8):
        unique.append(f"{term} Consultant {len(unique)}")
    counts = _allocate(target, [1] * len(unique[:target]))
    chosen = unique[: len(counts)]
    members: list[Member] = []
    engineer_seen = False
    for title, headcount in zip(chosen, counts, strict=True):
        contract = any(word in title.lower() for word in _CONTRACT)
        does_task = "engineer" in title.lower() and not engineer_seen and rank < 4
        engineer_seen = engineer_seen or does_task
        members.append(
            Member(
                title=title,
                responsibility=f"Represent {project} in meetings about {problem.objects[0]}.",
                headcount=headcount,
                annual_cost=0 if contract else salary + (20_000 if "Lead" in title or "Architect" in title else 0),
                department="Delivery" if not contract else "Consultancy",
                reports_to="Steering Committee" if title == "Transformation Lead" else "Transformation Lead",
                does_the_original_task=does_task,
            )
        )
    if rank < 4 and not any(member.does_the_original_task for member in members):
        members[-1].does_the_original_task = True
    if sum(member.headcount for member in members) != target:
        raise UsageError("team headcount did not match the requested size")
    rng.random()
    return members


def estimate_budget(request: Request, rank: int, services: list[Service], infrastructure: list[Infrastructure], team: list[Member], phases: list[Phase], styles: tuple[object, ...]) -> Estimates:
    """Price the programme so every total is the sum of the figures beside it."""
    total_months = sum(phase.months for phase in phases)
    groups = _duration_groups(phases)
    infra_count = sum(item.count for item in infrastructure)
    factor = sum(getattr(style, "cost_factor", 1.0) for style in styles) / len(styles)
    development = int(len(services) * 2_500 * max(rank, 1) * factor)
    infrastructure_budget = infra_count * request.infra_unit * 3
    consultancy = sum(member.headcount * request.consultancy_day * total_months * 4 for member in team if member.annual_cost == 0)
    licensing = 0 if any(getattr(style, "name", "") == "open-source" for style in styles) else len(services) * 1_200 * max(rank, 1)
    staffing = sum(member.headcount * member.annual_cost * total_months // 12 for member in team)
    monthly = infra_count * request.infra_unit
    annual = monthly * 12
    contingency = (development + infrastructure_budget + consultancy + licensing + staffing) * 15 // 100
    maintenance = annual * 20 // 100
    ownership = development + infrastructure_budget + consultancy + licensing + staffing + annual + contingency + maintenance
    return Estimates(
        currency=request.currency,
        discovery_months=groups["discovery"],
        testing_months=groups["testing"],
        procurement_months=groups["procurement"],
        deployment_months=groups["deployment"],
        implementation_months=groups["implementation"],
        total_months=total_months,
        development_budget=development,
        infrastructure_budget=infrastructure_budget,
        consultancy_budget=consultancy,
        licensing=licensing,
        staffing_cost=staffing,
        monthly_operational=monthly,
        annual_operational=annual,
        contingency=contingency,
        maintenance=maintenance,
        total_cost_of_ownership=ownership,
        fictional=True,
    )


def generate_phases(total_months: int, styles: tuple[object, ...], rank: int) -> list[Phase]:
    """Split the project duration into phases that add back to that duration."""
    names = ["Discovery", "Stakeholder workshops", "Architecture reviews"]
    if rank >= 4 or any(getattr(style, "name", "") == "government" for style in styles):
        names.append("Procurement")
    names.extend(("Proof of concept", "Pilot", "Implementation", "Testing programme"))
    if rank >= 3:
        names.append("Governance approvals")
    names.append("Production readiness")
    if rank >= 5:
        names.append("Transformation")
    weights = [2 if name in {"Discovery", "Implementation", "Testing programme", "Procurement", "Transformation"} else 1 for name in names]
    months = _allocate(max(total_months, 1), weights)
    phases: list[Phase] = []
    for index, (name, span) in enumerate(zip(names, months, strict=True)):
        phases.append(Phase(name=name, months=span, depends_on=[] if index == 0 else [names[index - 1]]))
    return phases


def generate_scope(problem: Problem, rank: int, intensity: int, count: int | None, rng: random.Random) -> list[ScopeItem]:
    """Add requirements that were not in the original sentence."""
    if intensity < 0:
        raise UsageError("scope intensity cannot be negative")
    target = count if count is not None else min(len(SCOPE_CATEGORIES), intensity + rank)
    categories = list(SCOPE_CATEGORIES)
    rng.shuffle(categories)
    items = [ScopeItem(category="original", requirement=problem.text, original=True)]
    for category in categories[:target]:
        items.append(ScopeItem(category=category, requirement=f"Add {category} for {problem.objects[0]}, which the request did not mention.", original=False))
    return items


def generate_risks(problem: Problem, services: list[Service], team: list[Member], count: int, rng: random.Random) -> list[Risk]:
    """Write a risk register. Severity is probability times impact."""
    subjects = [
        ("architecture", f"{services[0].name} is treated as the product"),
        ("infrastructure", "The estate is larger than the task"),
        ("dependencies", "A service depends on a neighbour that only exists to be depended on"),
        ("staffing", "The people doing the task are outnumbered by the people describing it"),
        ("vendors", "A vendor is required to confirm the problem still exists"),
        ("governance", "Approval takes longer than the original task"),
        ("security", f"A control is wrapped around {problem.objects[0]}"),
        ("scalability", "Capacity is planned for a demand that was not requested"),
        ("delivery", f"The programme forgets to {problem.actions[0]} {problem.objects[0]}"),
    ]
    if count < 1:
        raise UsageError("risk count must be at least 1")
    risks: list[Risk] = []
    owner = team[0].title
    for index in range(count):
        category, title = subjects[index % len(subjects)]
        probability = rng.randint(1, 5)
        impact = rng.randint(1, 5)
        severity = probability * impact
        risks.append(
            Risk(
                identifier=f"R{index + 1:03d}",
                title=title,
                description=f"If this lands, {problem.text} is still not done.",
                category=category,
                probability=probability,
                impact=impact,
                severity=severity,
                mitigation="Convene a working group and add another service.",
                owner=owner,
                residual=max(1, severity // 2),
            )
        )
    return risks


def generate_debt(services: list[Service], technologies: list[Technology], rank: int, rng: random.Random) -> list[DebtItem]:
    """Record debt for a system that has not been built."""
    causes = (
        ("abstraction", "An interface was introduced before a second implementation existed."),
        ("duplication", "Two services persist the same fact under different names."),
        ("dependencies", "Competing technologies were both declared strategic."),
        ("legacy", "A compatibility bridge was added for a system the task does not use."),
        ("workaround", "A temporary queue was added so a diagram could show a queue."),
        ("infrastructure", "An environment was created so the other environments would not feel lonely."),
    )
    items: list[DebtItem] = []
    for index, (category, cause) in enumerate(causes[: max(2, min(len(causes), rank + 1))]):
        items.append(
            DebtItem(
                identifier=f"D{index + 1:03d}",
                description=f"{services[index % len(services)].name} already needs a rewrite.",
                category=category,
                cause=cause,
                effort_days=rng.randint(5, 20) * rank,
                priority=("low", "medium", "high")[min(2, rank // 2)],
                team=services[index % len(services)].name,
                postponement="Schedule the repair after the transformation, which is also postponed.",
            )
        )
    if any(item.contradictory for item in technologies):
        items.append(
            DebtItem(
                "D100",
                "Contradictory technologies were accepted as a pair.",
                "dependencies",
                "The style asked for a joke.",
                15 * rank,
                "high",
                services[0].name,
                "Call the contradiction a transition.",
            )
        )
    return items


def generate_decisions(problem: Problem, names: Names, services: list[Service], technologies: list[Technology], rng: random.Random) -> list[Decision]:
    """Reject the simple option for reasons that mention the chosen stack."""
    chosen = technologies[0].name if technologies else "a platform"
    simple = f"a single function that would {problem.actions[0]} {problem.objects[0]}"
    return [
        Decision(
            identifier="ADR-001",
            title=f"Adopt {chosen} for {names.project}",
            status="accepted, regrettably",
            context=f"The request was: {problem.text}",
            decision=f"Build {services[0].name} on {chosen} and surround it with {len(services) - 1} further services.",
            justification=f"{chosen} appears in the selected stack, so the decision cites it.",
            alternatives=[simple, "a short script", "not building a platform"],
            rejected_because=["It would have solved the problem.", "It did not require a steering committee.", "It was difficult to put on a slide."],
            consequences=f"{names.acronym} now needs an operating model.",
            added_complexity=f"{len(services)} services and {chosen}.",
        )
    ]


def generate_documents(request: Request, names: Names, problem: Problem, estimates: Estimates, services: list[Service]) -> list[Document]:
    """Write the documents the caller asked for, using the same names and figures."""
    kinds = DOCUMENT_KINDS if request.complete else request.documents
    unknown = [kind for kind in kinds if kind not in DOCUMENT_KINDS]
    if unknown:
        raise UsageError(f"unknown document {unknown[0]!r}")
    documents: list[Document] = []
    for kind in kinds:
        title = kind.replace("-", " ").title()
        cost = f"{estimates.total_cost_of_ownership} {estimates.currency}"
        body = f"{title} for {names.project} ({names.acronym}). Problem: {problem.text}. Services: {len(services)}. Fictional total cost of ownership: {cost}. {DISCLAIMER}"
        documents.append(Document(kind=kind, title=title, body=body))
    return documents


def score_proposal(
    services: list[Service],
    infrastructure: list[Infrastructure],
    technologies: list[Technology],
    team: list[Member],
    estimates: Estimates,
    scope: list[ScopeItem],
    documents: list[Document],
    layers: int,
    buzzword_density: int,
    weights: dict[str, int],
    objects: int,
) -> Score:
    """Score the satire from 0 to 100. The number is fictional."""
    applied = dict(DEFAULT_WEIGHTS)
    unknown = [name for name in weights if name not in applied]
    if unknown:
        raise ConfigError(f"unknown score weight {unknown[0]!r}")
    applied.update(weights)
    dependency_count = sum(len(service.dependencies) for service in services)
    necessary_lines = 40 + 15 * max(objects, 1)
    proposed_lines = necessary_lines * max(layers, 1) * max(len(services), 1)
    necessary_cost = 500
    components = {
        "architectural": min(100, len(services) * 8),
        "infrastructure": min(100, sum(item.count for item in infrastructure) * 4),
        "dependencies": min(100, (dependency_count + max(0, len(technologies) - 3)) * 5),
        "abstraction": min(100, layers * 12),
        "operations": min(100, sum(1 for item in infrastructure if item.kind == "environment") * 15),
        "staffing": min(100, sum(member.headcount for member in team) * 4),
        "financial": min(100, estimates.total_cost_of_ownership // max(necessary_cost, 1)),
        "governance": min(100, len(documents) * 8 + layers * 6),
        "scope": min(100, sum(1 for item in scope if not item.original) * 8),
        "buzzwords": min(100, buzzword_density * 18),
    }
    weight_total = sum(applied.values()) or 1
    overall = round(sum(components[name] * applied[name] for name in components) / weight_total)
    overall = max(0, min(100, overall))
    classification = CLASSIFICATIONS[-1][1]
    for limit, label in CLASSIFICATIONS:
        if overall <= limit:
            classification = label
            break
    return Score(
        components=components,
        weights=applied,
        overall=overall,
        classification=classification,
        necessary_lines=necessary_lines,
        proposed_lines=proposed_lines,
        complexity_multiplier=round(proposed_lines / necessary_lines, 2),
        cost_multiplier=round(estimates.total_cost_of_ownership / necessary_cost, 2),
        time_multiplier=float(estimates.total_months),
        business_value="Negligible. The figure is fictional.",
        unnecessary_dependencies=max(0, len(technologies) - 1),
        unnecessary_layers=max(0, layers - 1),
        fictional=True,
    )


def _profile(rank: int) -> Level:
    for level in LEVELS.values():
        if level.rank == rank:
            return level
    raise UsageError(f"unknown complexity rank {rank}")


def _check_request(request: Request) -> None:
    if not request.styles:
        raise UsageError("choose at least one style")
    if request.service_count is not None and request.service_count < 1:
        raise UsageError("service count must be at least 1")
    if request.team_size is not None and request.team_size < 1:
        raise UsageError("team size must be at least 1")
    if request.buzzword_density < 0:
        raise UsageError("buzzword density cannot be negative")
    if not request.problem.strip():
        raise UsageError("the problem must not be empty")


def _months(base: int, styles: tuple[object, ...]) -> int:
    factor = sum(getattr(style, "cost_factor", 1.0) for style in styles) / len(styles)
    return max(1, round(base * factor))


def _allocate(total: int, weights: list[int]) -> list[int]:
    whole = sum(weights) or 1
    shares = [total * weight // whole for weight in weights]
    shares[-1] += total - sum(shares)
    return shares


def _duration_groups(phases: list[Phase]) -> dict[str, int]:
    groups = {"discovery": 0, "testing": 0, "procurement": 0, "deployment": 0, "implementation": 0}
    mapping = {
        "Discovery": "discovery",
        "Stakeholder workshops": "discovery",
        "Architecture reviews": "discovery",
        "Testing programme": "testing",
        "Procurement": "procurement",
        "Production readiness": "deployment",
        "Governance approvals": "deployment",
    }
    for phase in phases:
        groups[mapping.get(phase.name, "implementation")] += phase.months
    return groups


def _assign_service_technology(services: list[Service], technologies: list[Technology], styles: tuple[object, ...], rng: random.Random) -> None:
    names = [item.name for item in technologies] or ["a committee"]
    protocols = [protocol for style in styles for protocol in getattr(style, "protocols", ("REST",))]
    for index, service in enumerate(services):
        service.technologies = [names[index % len(names)]]
        if len(names) > 1 and rng.random() > 0.6:
            service.technologies.append(names[(index + 1) % len(names)])
        service.protocol = protocols[index % len(protocols)] if protocols else service.protocol


def _category(name: str) -> str:
    for category, options in TECHNOLOGIES.items():
        if name in options:
            return category
    return "other"


def _unique(base: str, used: set[str]) -> str:
    name = base
    suffix = 2
    while name in used:
        name = f"{base} {suffix}"
        suffix += 1
    used.add(name)
    return name


def _named(services: list[Service], category: str) -> str:
    for service in services:
        if service.category == category:
            return service.name
    return services[0].name


def _architecture_text(names: Names, services: list[Service], infrastructure: list[Infrastructure]) -> str:
    relations = [f"{service.name} depends on {', '.join(service.dependencies)}" for service in services if service.dependencies]
    estate = ", ".join(f"{item.count} {item.kind}" for item in infrastructure if item.kind != "environment")
    return f"{names.platform} places {services[0].name} at the edge. {' '.join(relations)}. Estate: {estate}."


def _deployment(styles: tuple[object, ...], infrastructure: list[Infrastructure]) -> str:
    style = getattr(styles[0], "deployment", "cloud")
    environments = [item.name for item in infrastructure if item.kind == "environment"]
    return f"{style} deployment across {', '.join(environments)}."


def _storage_text(services: list[Service], technologies: list[Technology]) -> str:
    stores = [service.storage for service in services if service.storage != "none"]
    databases = [item.name for item in technologies if item.category == "database"]
    return f"Stores: {', '.join(stores) or 'none'}. Databases: {', '.join(databases) or 'a diagram of a database'}."


def _security(rank: int, styles: tuple[object, ...]) -> str:
    extra = " A dedicated control is added because the security style was selected." if any(getattr(style, "name", "") == "security" for style in styles) else ""
    return f"{rank + 1} control layers sit in front of the task.{extra}"


def _availability(rank: int) -> str:
    return f"Target availability is 99.{min(rank, 4)}% for a task that previously had no availability target."


def _staffing_summary(team: list[Member]) -> str:
    headcount = sum(member.headcount for member in team)
    direct = sum(member.headcount for member in team if member.does_the_original_task)
    return f"{headcount} people are assigned. {direct} of them are expected to do the original task."


def _summary(names: Names, problem: Problem, level: str, buzz: str) -> str:
    classified = "The problem was classified." if problem.classified else "The problem could not be classified, so it was treated as a general capability."
    flavour = f" Vocabulary in use: {buzz}." if buzz else ""
    return f"{names.project} ({names.acronym}), codename {names.codename}, answers “{problem.text}” at {level} intensity. {classified}{flavour} {DISCLAIMER}"


def _justification(names: Names, technologies: list[Technology], buzz: str, problem: Problem) -> str:
    stack = ", ".join(item.name for item in technologies[:4]) or "a slide"
    flavour = f" The strategic language is {buzz}." if buzz else ""
    return f"{names.acronym} adopts {stack} so that {problem.objects[0]} can be governed.{flavour}"


def _buzz(styles: tuple[object, ...], density: int, extra: tuple[str, ...], rng: random.Random) -> str:
    pool: list[str] = []
    for style in styles:
        pool.extend(BUZZWORDS.get(getattr(style, "name", ""), ()))
    pool.extend(extra)
    pool = list(dict.fromkeys(pool))
    if density <= 0 or not pool:
        return ""
    if density >= 5:
        return ", ".join(rng.choice(pool) for _ in range(density))
    return ", ".join(rng.sample(pool, k=min(density, len(pool))))


def _register() -> None:
    register_generator("names", name_project)
    register_generator("services", generate_services)
    register_generator("technologies", select_technologies)
    register_generator("infrastructure", generate_infrastructure)
    register_generator("team", generate_team)
    register_generator("estimates", estimate_budget)
    register_generator("risks", generate_risks)
    register_generator("scope", generate_scope)
    register_generator("debt", generate_debt)
    register_generator("decisions", generate_decisions)
    register_generator("documents", generate_documents)
    register_generator("score", score_proposal)


_register()
