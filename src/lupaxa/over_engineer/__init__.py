"""Enterprise solutions to problems you don't have.

Generation is procedural and offline. Analysis only reads files.
Every cost, team, and schedule produced by generation is fictional satire.
"""

from .analyse import analyse_project
from .catalog import register_analysis_rule, register_generator, register_level, register_style
from .diagrams import render_diagram, render_image
from .factory import (
    Request,
    estimate_budget,
    generate,
    generate_debt,
    generate_decisions,
    generate_documents,
    generate_infrastructure,
    generate_phases,
    generate_risks,
    generate_scope,
    generate_services,
    generate_team,
    name_project,
    score_proposal,
    select_technologies,
)
from .interpret import example_problems, interpret, random_problem
from .model import Analysis, Proposal
from .render import render
from .version import __version__, get_version

__all__ = [
    "Analysis",
    "Proposal",
    "Request",
    "__version__",
    "analyse_project",
    "estimate_budget",
    "example_problems",
    "generate",
    "generate_debt",
    "generate_decisions",
    "generate_documents",
    "generate_infrastructure",
    "generate_phases",
    "generate_risks",
    "generate_scope",
    "generate_services",
    "generate_team",
    "get_version",
    "interpret",
    "name_project",
    "random_problem",
    "register_analysis_rule",
    "register_generator",
    "register_level",
    "register_style",
    "render",
    "render_diagram",
    "render_image",
    "score_proposal",
    "select_technologies",
]
