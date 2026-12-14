"""Turn a free-text problem into the nouns and verbs a programme can misuse."""

from __future__ import annotations

import random
import re

from .catalog import EXAMPLES
from .model import Problem

_STOP = frozenset(
    {
        "a",
        "an",
        "the",
        "and",
        "or",
        "of",
        "to",
        "for",
        "in",
        "on",
        "at",
        "by",
        "with",
        "from",
        "into",
        "over",
        "under",
        "how",
        "what",
        "when",
        "where",
        "who",
        "whom",
        "which",
        "that",
        "this",
        "these",
        "those",
        "it",
        "its",
        "be",
        "is",
        "are",
        "was",
        "were",
        "do",
        "does",
        "did",
        "done",
        "not",
        "no",
        "yes",
        "please",
        "just",
        "than",
        "then",
        "so",
        "if",
    }
)
_VERBS = frozenset(
    {
        "add",
        "count",
        "remind",
        "rename",
        "show",
        "keep",
        "list",
        "send",
        "store",
        "share",
        "print",
        "sort",
        "filter",
        "backup",
        "restore",
        "delete",
        "update",
        "create",
        "make",
        "build",
        "track",
        "schedule",
        "notify",
        "water",
        "drink",
        "pack",
        "display",
        "calculate",
        "convert",
        "sync",
        "export",
        "import",
        "approve",
        "review",
        "compare",
        "merge",
        "split",
    }
)
_RESOURCES = frozenset(
    {
        "file",
        "files",
        "tea",
        "teas",
        "plant",
        "plants",
        "date",
        "dates",
        "lunch",
        "lunches",
        "number",
        "numbers",
        "user",
        "users",
        "office",
        "kettle",
        "kettles",
        "database",
        "message",
        "messages",
    }
)


def interpret(text: str) -> Problem:
    """Extract actions, objects, and implied inputs from arbitrary text."""
    tokens = [token.lower() for token in re.findall(r"[A-Za-z][A-Za-z0-9_-]*", text)]
    actions = [token for token in tokens if token in _VERBS]
    objects = [token for token in tokens if token not in _STOP and token not in _VERBS]
    classified = bool(objects or actions)
    if not objects:
        objects = ["capability"]
    resources = [token for token in objects if token in _RESOURCES] or objects[:2]
    actors = ["operator"]
    if any(token in {"user", "users", "customer", "customers", "team"} for token in tokens):
        actors = ["user", "operator"]
    term = objects[0]
    return Problem(
        text=text.strip() or "an unspecified task",
        actions=actions or ["handle"],
        objects=list(dict.fromkeys(objects)),
        resources=list(dict.fromkeys(resources)),
        domain_terms=list(dict.fromkeys(objects))[:6],
        actors=actors,
        inputs=[f"a request concerning {term}"],
        outputs=[f"a recorded decision about {term}"],
        classified=classified,
    )


def example_problems() -> tuple[str, ...]:
    """Return the built-in example problems."""
    return EXAMPLES


def random_problem(rng: random.Random) -> str:
    """Build a problem from fragments, or pick a built-in example."""
    if rng.random() < 0.5:
        return rng.choice(EXAMPLES)
    verb = rng.choice(("count", "remind", "rename", "list", "approve"))
    noun = rng.choice(("kettle", "plant", "lunch", "file", "badge", "mug"))
    return f"{verb} the office {noun}".capitalize()
