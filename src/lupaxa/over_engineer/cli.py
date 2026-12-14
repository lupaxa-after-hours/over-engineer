"""Command-line interface. Generation is satire. Analysis only reads."""

from __future__ import annotations

import argparse
import json
import os
import random
import string
import sys
from pathlib import Path

from .ai import OllamaProvider, generation_prompt, proposal_from_model
from .analyse import analyse_project
from .catalog import DOCUMENT_KINDS, LEVELS, STYLES, TECHNOLOGIES, Level, Style, register_style
from .compare import compare_results
from .config import apply_environment, load_config
from .diagrams import render_diagram, render_image
from .errors import AiError, AnalysisError, ConfigError, OverEngineerError, UsageError
from .factory import Request, generate
from .interpret import example_problems, interpret, random_problem
from .model import Analysis, Proposal
from .render import render
from .version import get_version

COMMANDS = {"generate", "analyse", "compare", "score", "diagram", "styles", "levels", "technologies", "examples", "random", "validate"}


def main(argv: list[str] | None = None) -> int:
    """Run one over-engineer command and return an exit code."""
    args_in = list(sys.argv[1:] if argv is None else argv)
    if args_in and args_in[0] not in COMMANDS and args_in[0] not in {"-h", "--help", "--version"} and not args_in[0].startswith("-"):
        args_in = ["generate", *args_in]
    parser = _parser()
    args = parser.parse_args(args_in)
    if args.version:
        print(f"over-engineer {get_version()}")
        return 0
    if args.command is None:
        parser.print_help(sys.stderr)
        return 2
    try:
        return _dispatch(args)
    except (UsageError, ConfigError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except AnalysisError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 3
    except AiError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 4
    except OverEngineerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def _parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(prog="over-engineer", description="Enterprise solutions to problems you don't have. Output is fictional satire unless it is a measured analysis.")
    parser.add_argument("--version", action="store_true", help="Show version information and exit.")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--config", help="JSON or YAML configuration file.")
    common.add_argument("--format", default="text", choices=("text", "json", "yaml", "markdown", "html", "csv"))
    common.add_argument("--output", help="Write the result to this file instead of stdout.")
    common.add_argument("--no-colour", action="store_true", help="Disable coloured output.")
    common.add_argument("--verbose", action="store_true", help="Print the interpreted problem to stderr.")
    common.add_argument("--level", help="Complexity level name or rank.")
    common.add_argument("--style", action="append", default=None, help="Architectural style. Repeat to combine styles.")
    common.add_argument("--seed", type=int, default=None)
    common.add_argument("--services", type=int, default=None, help="Exact service count.")
    common.add_argument("--team", type=int, default=None, help="Exact team size.")
    common.add_argument("--creep", type=int, default=None, help="Scope-creep intensity.")
    common.add_argument("--buzzwords", type=int, default=None, help="Buzzword density.")
    common.add_argument("--currency", default=None)
    common.add_argument("--require-tech", action="append", default=None)
    common.add_argument("--exclude-tech", action="append", default=None)
    common.add_argument("--require-category", action="append", default=None)
    common.add_argument("--exclude-category", action="append", default=None)
    common.add_argument("--document", action="append", default=None, help=f"One of {', '.join(DOCUMENT_KINDS)}.")
    common.add_argument("--complete", action="store_true", help="Generate every corporate document.")
    common.add_argument("--naming", default=None, help="platform, framework, service, ecosystem, initiative, programme, or transformation.")
    common.add_argument("--salary", type=int, default=None)
    common.add_argument("--consultancy-day", type=int, default=None)
    common.add_argument("--infra-unit", type=int, default=None)
    common.add_argument("--ai", action="store_true", help="Use an explicit AI provider instead of procedural generation.")
    common.add_argument("--model", default=None)
    common.add_argument("--endpoint", default=None)
    common.add_argument("--timeout", type=float, default=None)
    common.add_argument("--allow-project-data", action="store_true", help="Permit project notes to be sent to the AI provider.")
    common.add_argument("--project-notes", default="")
    commands = parser.add_subparsers(dest="command")
    generate = commands.add_parser("generate", parents=[common], help="Generate an overengineered solution.")
    generate.add_argument("problem", nargs="*")
    analyse = commands.add_parser("analyse", parents=[common], help="Analyse a project without executing it.")
    analyse.add_argument("path")
    analyse.add_argument("--purpose", default="")
    analyse.add_argument("--scale", default="")
    analyse.add_argument("--professional", action="store_true", help="Omit satirical commentary.")
    analyse.add_argument("--threshold", action="append", default=None, help="name=value override.")
    analyse.add_argument("--suppress", action="append", default=None)
    analyse.add_argument("--include", action="append", default=None)
    analyse.add_argument("--exclude", action="append", default=None)
    analyse.add_argument("--fail-over", type=int, default=None, help="Exit 1 when the heuristic score is above this value.")
    compare = commands.add_parser("compare", parents=[common], help="Compare two analysis or proposal files.")
    compare.add_argument("left")
    compare.add_argument("right")
    score = commands.add_parser("score", parents=[common], help="Score a proposal file or analyse a path.")
    score.add_argument("target")
    score.add_argument("--fail-over", type=int, default=None)
    diagram = commands.add_parser("diagram", parents=[common], help="Draw the architecture of a problem or a saved proposal.")
    diagram.add_argument("problem", nargs="*")
    diagram.add_argument("--input", help="Saved proposal JSON.")
    diagram.add_argument("--diagram-format", default="mermaid", choices=("mermaid", "dot", "plantuml", "text"))
    diagram.add_argument("--direction", default="TB")
    diagram.add_argument("--detail", default="medium")
    diagram.add_argument("--image", choices=("svg", "png"))
    commands.add_parser("styles", parents=[common], help="List architectural styles.")
    commands.add_parser("levels", parents=[common], help="List complexity levels.")
    commands.add_parser("technologies", parents=[common], help="List known technologies.")
    commands.add_parser("examples", parents=[common], help="List built-in example problems.")
    random_command = commands.add_parser("random", parents=[common], help="Generate a solution for a random problem.")
    random_command.add_argument("--problem-only", action="store_true", help="Print the chosen problem and stop.")
    validate = commands.add_parser("validate", parents=[common], help="Validate configuration and custom templates.")
    validate.add_argument("config_path", nargs="?")
    return parser


def _dispatch(args: argparse.Namespace) -> int:
    command = args.command
    if command == "styles":
        return _emit(args, {"styles": [_style_dict(style) for style in _unique(STYLES)]})
    if command == "levels":
        return _emit(args, {"levels": [_level_dict(level) for level in _unique_levels()]})
    if command == "technologies":
        return _emit(args, {"technologies": {key: list(value) for key, value in TECHNOLOGIES.items()}})
    if command == "examples":
        return _emit(args, {"examples": list(example_problems())})
    if command == "validate":
        path = args.config_path or args.config
        if not path:
            raise UsageError("validate needs a configuration path")
        config = _configuration(path)
        _install_custom(config)
        return _emit(args, {"valid": True, "styles": sorted(STYLES), "levels": [level.title for level in _unique_levels()]})
    if command == "compare":
        return _emit(args, compare_results(_read_json(args.left), _read_json(args.right)))
    if command == "analyse":
        return _analyse(args, args.path)
    if command == "score":
        return _score(args)
    if command == "diagram":
        return _diagram(args)
    if command == "random" and args.problem_only:
        problem = random_problem(random.Random(args.seed))
        return _emit(args, {"problem": problem})
    problem = _problem_text(args)
    if args.verbose:
        seen = interpret(problem)
        print(f"actions: {', '.join(seen.actions)}; objects: {', '.join(seen.objects)}", file=sys.stderr)
    proposal = _proposal(args, problem)
    if command == "random":
        return _emit(args, proposal)
    return _emit(args, proposal)


def _analyse(args: argparse.Namespace, path: str) -> int:
    thresholds = _thresholds(getattr(args, "threshold", None) or [])
    analysis = analyse_project(
        path,
        purpose=getattr(args, "purpose", ""),
        scale=getattr(args, "scale", ""),
        professional=getattr(args, "professional", False),
        thresholds=thresholds,
        suppress=tuple(getattr(args, "suppress", None) or []),
        include=tuple(getattr(args, "include", None) or []),
        exclude=tuple(getattr(args, "exclude", None) or []),
    )
    _emit(args, analysis)
    limit = getattr(args, "fail_over", None)
    if limit is not None and analysis.overall > limit:
        print(f"error: heuristic score {analysis.overall} is above {limit}", file=sys.stderr)
        return 1
    return 0


def _score(args: argparse.Namespace) -> int:
    target = Path(args.target)
    if target.is_file() and target.suffix == ".json":
        payload = _read_json(target)
        if "score" in payload and isinstance(payload["score"], dict):
            result = payload["score"]
            code = _emit(args, result)
            limit = args.fail_over
            overall = int(result.get("overall", 0))
            if limit is not None and overall > limit:
                return 1
            return code
    return _analyse(args, args.target)


def _diagram(args: argparse.Namespace) -> int:
    proposal = Proposal.from_dict(_read_json(args.input)) if args.input else _proposal(args, _problem_text(args))
    if args.image:
        payload = render_image(proposal, args.diagram_format, args.image)
        if args.output:
            Path(args.output).write_bytes(payload)
        else:
            sys.stdout.buffer.write(payload)
        return 0
    text = render_diagram(proposal, args.diagram_format, direction=args.direction, detail=args.detail)
    return _write(args, text if text.endswith("\n") else text + "\n")


def _proposal(args: argparse.Namespace, problem: str) -> Proposal:
    """Generate a proposal, or ask an explicit AI provider when ``--ai`` is set."""
    config = _configuration(args.config) if args.config else {}
    config = apply_environment(config)
    _install_custom(config)
    if args.ai:
        provider = OllamaProvider(
            model=args.model or str(config.get("model", "llama3.2")),
            endpoint=args.endpoint or str(config.get("endpoint", "http://127.0.0.1:11434")),
            timeout=args.timeout or float(str(config.get("timeout", 30))),
        )
        prompt = generation_prompt(problem, allow_project_data=args.allow_project_data, project_notes=args.project_notes)
        return proposal_from_model(provider.complete(prompt))
    return generate(_request(args, config, problem))


def _request(args: argparse.Namespace, config: dict[str, object], problem: str) -> Request:
    """Build a generation request. Explicit flags beat the configuration file."""
    return Request(
        problem=problem,
        level=_setting(args.level, config, "level", "3"),
        styles=_styles(args, config),
        seed=_optional_int(args.seed, config, "seed"),
        service_count=_optional_int(args.services, config, "services"),
        team_size=_optional_int(args.team, config, "team"),
        creep=_required_int(args.creep, config, "creep", 2),
        buzzword_density=_required_int(args.buzzwords, config, "buzzword_density", 2),
        currency=_setting(args.currency, config, "currency", "GBP"),
        required_technologies=_strings(args.require_tech, config, "required_technologies"),
        excluded_technologies=_strings(args.exclude_tech, config, "excluded_technologies"),
        required_categories=_strings(args.require_category, config, "required_categories"),
        excluded_categories=_strings(args.exclude_category, config, "excluded_categories"),
        documents=_strings(args.document, config, "documents"),
        complete=bool(args.complete or config.get("complete", False)),
        salary=_required_int(args.salary, config, "salary", 95_000),
        consultancy_day=_required_int(args.consultancy_day, config, "consultancy_day", 1_800),
        infra_unit=_required_int(args.infra_unit, config, "infra_unit", 400),
        naming=_setting(args.naming, config, "naming", ""),
        buzzwords=_strings(None, config, "buzzwords"),
    )


def _styles(args: argparse.Namespace, config: dict[str, object]) -> tuple[str, ...]:
    """Resolve style names from the command line, then the configuration."""
    if args.style:
        return tuple(str(item) for item in args.style)
    return _strings(None, config, "styles") or ("enterprise",)


def _setting(cli: str | None, config: dict[str, object], key: str, fallback: str) -> str:
    """Pick a string setting."""
    if cli:
        return cli
    raw = config.get(key, fallback)
    return fallback if raw is None else str(raw)


def _optional_int(cli: int | None, config: dict[str, object], key: str) -> int | None:
    """Pick an optional integer. An absent value stays absent."""
    if cli is not None:
        return cli
    raw = config.get(key)
    if raw is None:
        return None
    return int(str(raw))


def _required_int(cli: int | None, config: dict[str, object], key: str, fallback: int) -> int:
    """Pick an integer, using the fallback when nobody set it."""
    if cli is not None:
        return cli
    raw = config.get(key, fallback)
    return fallback if raw is None else int(str(raw))


def _strings(cli: list[str] | None, config: dict[str, object], key: str) -> tuple[str, ...]:
    """Pick a tuple of strings from a repeated flag or a configuration value."""
    if cli:
        return tuple(cli)
    raw = config.get(key, ())
    if isinstance(raw, str):
        return tuple(part.strip() for part in raw.split(",") if part.strip())
    if isinstance(raw, (list, tuple)):
        return tuple(str(item) for item in raw)
    return ()


def _configuration(path: str | None) -> dict[str, object]:
    if not path:
        return apply_environment({})
    return apply_environment(load_config(path))


def _install_custom(config: dict[str, object]) -> None:
    """Register custom styles and reject unknown template fields."""
    custom = config.get("custom_styles", [])
    if not isinstance(custom, list):
        raise ConfigError("custom_styles must be a list")
    for raw in custom:
        if not isinstance(raw, dict) or "name" not in raw:
            raise ConfigError("a custom style needs a name")
        register = Style(
            name=str(raw["name"]),
            summary=str(raw.get("summary", "A custom style.")),
            technologies=tuple(raw.get("technologies", ("Python",))),
            terms=tuple(raw.get("terms", ("custom",))),
            roles=tuple(raw.get("roles", ("Custom Lead",))),
            protocols=tuple(raw.get("protocols", ("REST",))),
            deployment=str(raw.get("deployment", "cloud")),
            cost_factor=float(raw.get("cost_factor", 1)),
            redundant=bool(raw.get("redundant", False)),
            contradictions=tuple(tuple(pair) for pair in raw.get("contradictions", [])),
        )
        register_style(register)
    templates = config.get("templates", [])
    if isinstance(templates, list):
        _validate_templates(templates)


def _validate_templates(templates: list[object]) -> None:
    """Reject template fields the naming engine does not know."""
    allowed = {"term", "object", "project", "acronym"}
    for template in templates:
        if not isinstance(template, str):
            raise ConfigError("templates must be strings")
        fields = {name for _, name, _, _ in string.Formatter().parse(template) if name}
        unknown = fields - allowed
        if unknown:
            raise ConfigError(f"unknown template field {sorted(unknown)[0]}")


def _problem_text(args: argparse.Namespace) -> str:
    if getattr(args, "command", "") == "random":
        return random_problem(random.Random(args.seed))
    words = getattr(args, "problem", None) or []
    if not words:
        raise UsageError("provide a problem, or use the random command")
    return " ".join(words)


def _emit(args: argparse.Namespace, value: Proposal | Analysis | dict[str, object]) -> int:
    """Render a result and write it to stdout or ``--output``."""
    text = render(value, args.format, colour=_colour(args))
    return _write(args, text)


def _write(args: argparse.Namespace, text: str) -> int:
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


def _colour(args: argparse.Namespace) -> bool:
    """Use colour only for a terminal, and only for text."""
    if args.no_colour or os.environ.get("NO_COLOR") or args.format != "text":
        return False
    return sys.stdout.isatty()


def _read_json(path: str | Path) -> dict[str, object]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"could not read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"{path} is not an object")
    return data


def _thresholds(items: list[str]) -> dict[str, int]:
    parsed: dict[str, int] = {}
    for item in items:
        if "=" not in item:
            raise UsageError(f"threshold {item!r} must look like name=value")
        name, _, raw = item.partition("=")
        parsed[name] = int(raw)
    return parsed


def _unique(mapping: dict[str, Style]) -> list[Style]:
    seen: list[Style] = []
    for style in mapping.values():
        if style not in seen:
            seen.append(style)
    return sorted(seen, key=lambda item: item.name)


def _unique_levels() -> list[Level]:
    seen: list[Level] = []
    for level in LEVELS.values():
        if level not in seen:
            seen.append(level)
    return sorted(seen, key=lambda item: item.rank)


def _style_dict(style: Style) -> dict[str, object]:
    return {"name": style.name, "summary": style.summary, "deployment": style.deployment, "technologies": list(style.technologies)}


def _level_dict(level: Level) -> dict[str, object]:
    return {"name": level.name, "rank": level.rank, "title": level.title, "summary": level.summary}
